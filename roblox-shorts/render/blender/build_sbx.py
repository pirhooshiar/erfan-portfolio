"""Sets + story props for "The Small Box" (Christmas, Roblox style, original, no text, no logos).

    blender -b --factory-startup -P blender/build_sbx.py                      # everything
    blender -b --factory-startup -P blender/build_sbx.py -- square props      # only some
    (or bpyenv/bin/python blender/build_sbx.py -- ...)

Sets (assets/sbx/<set>.glb): square, slope, peak, porch.
Props (assets/sbx/<prop>.glb): big_present, small_box, small_lid, smoke_box, note, rocket_sled, snow_bike, skate,
reindeer, sprout, sprout_glow, sprout_wrap, sleigh, driver, driver_hat, hoodie_folded, snow_rush, storm_rush,
gold_rush, ice_crack, aurora. Cast: blokko_tee (Blokko with the hoodie off, built with cast/castlib.py).

Same conventions as build_ggd.py: positions in THREE.JS coordinates through T(x, y, z); every set is built round the
origin with its own floor (shots: "ground": false). Props face +z (Three), origin on the ground under their middle.

Square: snow plaza y 0; the giant tree at (0, 0, -16) (needles reach r 9.5 at the bottom, so z > -6 is clear);
gifts under it z -10..-6; crowd area x -16..16, z -4..16; lamps at (+-12, -2), (+-14, 12).
Slope: snow floor y 0. Forest path x -3..3 along z +30..-40 (pines |x| > 5). Lake shelf: ice disc r 16 at (70, 0, -10),
top y 0.05. Climb ledge round (-70, 0, -10): cliff wall at z < -22, sit rock top y 1.55 at (-68, 0, -14).
Runway ramp: x -76..-64, from the ledge lip (z 4, y 0) down to (z 124, y -34) (slope 15.9 deg).
Peak: snow plateau r 44, y 0; sleigh drift at (-8, 0, -14); ramp from the lip at z 42 down to z 162, y -34
(same slope); town lights far below in +z.
Porch: deck top y 0.6, x -7..7, z -5..3; house wall z -5 (door x -1.5..1.5); steps down to the yard (y 0) at z 3..5.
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
from r6 import cyl, empty, mat, sphere, star, torus  # noqa: E402,F401
import build_p1v4 as bp  # noqa: E402  (town kit: building, lamp)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "sbx")
T, B, C = bp.T, bp.B, bp.C


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("sb_" + name, col, rough, metal, emit, es)


SNOW = lambda: M("snow", "#eef4fb", 0.9)  # noqa: E731
SNOW2 = lambda: M("snow_shade", "#dbe6f2", 0.9)  # noqa: E731
GOLD = lambda: M("gold", "#e9b23c", 0.3, 0.9)  # noqa: E731
GOLDGLOW = lambda: M("goldglow", "#ffe29a", 0.3, 0.2, emit="#ffc44a", es=3.0)  # noqa: E731
PINE = ["#2f6b44", "#2a5f3e", "#356f4a"]
BULBS = ["#ffcf5a", "#ff5a4a", "#4ad0ff", "#7aff7a", "#ffffff", "#ffb03a"]


def cone(name, r0, r1, h, pos, m, root, segs=12):
    """Upright cone (r0 at the bottom, r1 at the top), centre at the Three.js position."""
    ob = cyl(name, r0, h, T(*pos), m, root, segs=segs, bevel=0.0, radius2=r1)
    lo = [v.co for v in ob.data.vertices if v.co.z < 0]
    rb = sum(math.hypot(v.x, v.y) for v in lo) / max(1, len(lo))
    if abs(r0 - r1) > 1e-3 and abs(rb - r0) > abs(rb - r1):  # bmesh put radius1 on top: build it the other way round
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        ob = cyl(name, r1, h, T(*pos), m, root, segs=segs, bevel=0.0, radius2=r0)
    return ob


def bulb(name, pos, col, root, r=0.16):
    return sphere(name, r, T(*pos), M("bulb_" + col.lstrip("#"), col, 0.3, emit=col, es=4.0), root, segs=6)


def strand(root, nm, p0, p1, sag=1.0, step=1.3, cols=BULBS, r=0.16, wire=True):
    """String of lights from p0 to p1 (Three positions) hanging in a catenary-ish curve."""
    L = math.dist(p0, p1)
    n = max(2, int(L / step))
    for i in range(n + 1):
        u = i / n
        x, y, z = (p0[k] + (p1[k] - p0[k]) * u for k in range(3))
        y -= sag * math.sin(u * math.pi)
        bulb(f"{nm}B{i}", (x, y, z), cols[i % len(cols)], root, r)


def pine(root, nm, x, z, h=9.0, r=2.8, col=None, y0=0.0, snowy=True):
    col = col or PINE[hash(nm) % 3]
    B(nm + "Trunk", (0.7, h * 0.25, 0.7), (x, y0 + h * 0.125, z), M("trunk", "#6a4a32", 0.9), root, bevel=0.0)
    lv = M("pine_" + col.lstrip("#"), col, 0.85)
    for k, (f, rr) in enumerate(((0.18, 1.0), (0.42, 0.78), (0.64, 0.55))):
        th = h * 0.42
        cone(f"{nm}L{k}", r * rr, 0.15, th, (x, y0 + h * f + th / 2, z), lv, root, segs=9)
        if snowy:
            cone(f"{nm}S{k}", r * rr * 0.55, 0.1, th * 0.42, (x, y0 + h * f + th * 0.79, z), SNOW(), root, segs=9)


def mound(root, nm, x, z, r, y=0.0, flat=0.35, m=None, segs=10):
    return sphere(nm, r, T(x, y, z), m or SNOW(), root, scale=(1, 1, flat), segs=segs)


def mountain(root, nm, x, z, r, h, col="#5a6a9a", cap=True, y0=0.0, segs=9):
    cone(nm, r, r * 0.04, h, (x, y0 + h / 2, z), M("rock_" + col.lstrip("#"), col, 0.95), root, segs=segs)
    if cap:
        f = 0.38
        cone(nm + "Cap", r * f * 1.04, r * 0.04 * 1.05, h * f, (x, y0 + h - h * f / 2 + 0.05 * h * 0.02, z), SNOW(), root, segs=segs)


def ribbon_box(root, nm, w, h, d, pos, col, rib, bow=True, bevel=0.06):
    x, y, z = pos
    B(nm, (w, h, d), (x, y + h / 2, z), M("gift_" + col.lstrip("#"), col, 0.5), root, bevel=bevel)
    rm = M("ribbon_" + rib.lstrip("#"), rib, 0.35, 0.3)
    B(nm + "RX", (w + 0.04, h + 0.04, d * 0.16), (x, y + h / 2, z), rm, root, bevel=0.0)
    B(nm + "RZ", (w * 0.16, h + 0.04, d + 0.04), (x, y + h / 2, z), rm, root, bevel=0.0)
    if bow:
        s = min(w, d) * 0.22
        for sx in (-1, 1):
            torus(f"{nm}Bow{sx}", s, s * 0.32, T(x + sx * s * 0.9, y + h + s * 0.55, z), rm, root, rot=(90, 0, 0), segs=(14, 5))
        sphere(nm + "Knot", s * 0.45, T(x, y + h + s * 0.3, z), rm, root, segs=8)


# ------------------------------------------------------------------ town square (Christmas Eve)
TREE = (0.0, 0.0, -16.0)


TIERS = [(9.5, 3.0, 7.0), (8.0, 7.5, 6.5), (6.4, 11.5, 6.0), (4.8, 15.2, 5.6), (3.2, 18.6, 5.0), (1.8, 21.6, 4.0)]


def tree_r(y):
    """Outer radius of the giant tree's needles at height y."""
    best = 0.0
    for r, y0, h in TIERS:
        if y0 <= y <= y0 + h:
            u = (y - y0) / h
            best = max(best, r * (1 - u) + 0.6 * u)
    return best


def giant_tree(root):
    x0, _, z0 = TREE
    B("TreeTrunk", (2.0, 4.0, 2.0), (x0, 2.0, z0), M("trunk", "#6a4a32", 0.9), root, bevel=0.2)
    lv = M("treegreen", "#2e7048", 0.8)
    lv2 = M("treegreen2", "#286640", 0.8)
    for k, (r, y, h) in enumerate(TIERS):
        cone(f"TreeTier{k}", r, 0.6, h, (x0, y + h / 2, z0), lv if k % 2 else lv2, root, segs=16)
        cone(f"TreeSnow{k}", r * 0.5, 0.4, h * 0.35, (x0, y + h * 0.84, z0), SNOW(), root, segs=16)
    star("TreeStar", 1.9, 0.85, 0.5, T(x0, 26.6, z0), GOLDGLOW(), root)
    sphere("TreeStarGlow", 0.7, T(x0, 26.6, z0 + 0.2), GOLDGLOW(), root, segs=10)
    # garland of warm bulbs spiralling down (on the cone surface, just outside it)
    rnd = random.Random(3)
    n = 150
    for i in range(n):
        u = i / n
        y = 25.0 - u * 21.5
        rr = tree_r(y) + 0.22
        a = u * 2 * math.pi * 6.5
        bulb(f"TreeBulb{i}", (x0 + math.sin(a) * rr, y, z0 + math.cos(a) * rr), BULBS[i % 6] if i % 3 else "#ffd36a", root, r=0.2)
    # ornaments: glossy baubles on the needles
    orn = ["#d42f3a", "#e9b23c", "#3a7ad8", "#d42f3a", "#f2f2f2", "#9a4ad8"]
    for i in range(44):
        y = rnd.uniform(4.0, 22.5)
        rr = tree_r(y) + 0.1
        a = rnd.uniform(-1.9, 1.9) + (math.pi if i % 4 == 3 else 0)
        c = orn[i % len(orn)]
        sphere(f"TreeOrn{i}", 0.42, T(x0 + math.sin(a) * rr, y, z0 + math.cos(a) * rr), M("orn_" + c.lstrip("#"), c, 0.15, 0.6), root, segs=10)
    # gifts under the tree (the front stays clear for the Big Present / Small Box props)
    cols = [("#d42f3a", "#ffd34d"), ("#2f8a4a", "#f2f2f2"), ("#3a7ad8", "#ffd34d"), ("#f2f2f2", "#d42f3a"), ("#9a4ad8", "#ffd34d"),
            ("#e9b23c", "#d42f3a"), ("#d42f3a", "#2f8a4a"), ("#2fb0a8", "#ffffff")]
    for i in range(16):
        a = math.radians(-80 + i * (160 / 15)) + rnd.uniform(-0.04, 0.04)
        d = rnd.uniform(8.0, 9.4)
        gx, gz = x0 + math.sin(a) * d, z0 + math.cos(a) * d
        if abs(gx) < 3.2 and gz > -8.5:
            continue
        w = rnd.uniform(1.2, 2.2)
        h = rnd.uniform(1.0, 2.0)
        c, rb = cols[i % len(cols)]
        ribbon_box(root, f"Gift{i}", w, h, w * rnd.uniform(0.8, 1.1), (gx, 0.0, gz), c, rb)


def square(name="square"):
    r6.reset()
    root = empty("sbx_square")
    B("Plaza", (110, 0.2, 110), (0, -0.1, 0), SNOW(), root, bevel=0.0)
    B("Far", (600, 0.2, 600), (0, -0.3, 0), SNOW2(), root, bevel=0.0)
    C("TreeRing", 11.0, 0.08, (TREE[0], 0.04, TREE[2]), M("cobble", "#b9b0a6", 0.85), root, segs=48, bevel=0.0)
    C("TreeRingIn", 10.2, 0.1, (TREE[0], 0.05, TREE[2]), SNOW(), root, segs=48, bevel=0.0)
    giant_tree(root)
    # lamps with wreaths, strings of lights from the tree top out to the lamps and the buildings
    wr, bow = M("wreath", "#2e6e44", 0.8), M("bow_red", "#d42f3a", 0.5)
    lamps = ((-12, -2), (12, -2), (-14, 12), (14, 12), (-22, -14), (22, -14))
    for k, (lx, lz) in enumerate(lamps):
        bp.lamp(root, f"Lamp{k}", lx, lz)
        torus(f"LampWreath{k}", 0.75, 0.25, T(lx, 5.2, lz + 0.2), wr, root, rot=(90, 0, 0), segs=(16, 6))
        sphere(f"LampBow{k}", 0.25, T(lx, 4.5, lz + 0.45), bow, root, segs=8)
    top = (TREE[0], 25.4, TREE[2])
    for k, (px, pz) in enumerate(((-36, -6), (36, -6), (-30, 18), (30, 18), (-40, -30), (40, -30), (-14, 34), (14, 34))):
        strand(root, f"Str{k}", (top[0] + px * 0.03, top[1] - 0.5, top[2] + pz * 0.03), (px, 11.0, pz), sag=3.2, step=1.6)
    for k, (a_, b_) in enumerate((((-12, 8.6, -2), (12, 8.6, -2)), ((-14, 8.6, 12), (14, 8.6, 12)), ((-12, 8.6, -2), (-14, 8.6, 12)),
                                   ((12, 8.6, -2), (14, 8.6, 12)))):
        strand(root, f"Lmp{k}", a_, b_, sag=1.2, step=1.3, r=0.14)
    # snowbanks along the edges
    rnd = random.Random(8)
    for i in range(28):
        a = 2 * math.pi * i / 28
        mound(root, f"Bank{i}", math.sin(a) * 34 + rnd.uniform(-2, 2), math.cos(a) * 34 + rnd.uniform(-2, 2), rnd.uniform(2.2, 3.6))
    # buildings all round (lit windows, snow on the roofs, warm shop light)
    pal = [("#c9554a", "#fff2dc"), ("#4a7aa8", "#f2f6fa"), ("#3f7a5a", "#f4faee"), ("#b8864a", "#fff6e8"), ("#7a5aa0", "#f8f0fc"),
           ("#d9a05a", "#fffaf0"), ("#4a8a8a", "#f0fbfa"), ("#a84a6a", "#fff2f8")]
    awn = [("#d42f3a", "#ffffff"), ("#2f8a4a", "#ffffff"), ("#d42f3a", "#2f8a4a"), ("#e9b23c", "#ffffff")]
    _B = bp.B
    bp.B = lambda *a_, **k_: _B(*a_, **dict(k_, bevel=0.0))
    snowcap = SNOW()

    def bld(nm, x0, x1, z, h, i, face, axis="z", sd=0):
        c, t = pal[i % len(pal)]
        bp.building(root, nm, x0, x1, z, 10, h, c, t, seed=sd, face=face, awning=awn[i % 4], axis=axis)
        w = x1 - x0
        if axis == "z":
            _B(nm + "Roof", (w + 0.8, 0.7, 10.8), ((x0 + x1) / 2, h + 0.3, z - face * 5), snowcap, root, bevel=0.0)
        else:
            _B(nm + "Roof", (10.8, 0.7, w + 0.8), (z - face * 5, h + 0.3, (x0 + x1) / 2), snowcap, root, bevel=0.0)
    xs = [-50, -34, -18, 18, 34, 50]
    for i in range(len(xs) - 1):
        if xs[i] == -18:
            continue
        bld(f"BkBld{i}", xs[i] + 0.2, xs[i + 1] - 0.2, -44, 15 + (i * 5) % 9, i, 1, sd=i)
    for sx in (-1, 1):
        zs = [-38, -16, 6, 30]
        for i in range(len(zs) - 1):
            bld(f"SdBld{sx}_{i}", zs[i] + 0.2, zs[i + 1] - 0.2, sx * 44, 14 + (i * 7 + (sx > 0) * 3) % 10, i * 3 + (sx > 0), -sx, axis="x", sd=20 + i + (sx > 0) * 10)
    xs = [-50, -30, -10, 10, 30, 50]
    for i in range(len(xs) - 1):
        bld(f"FrBld{i}", xs[i] + 0.2, xs[i + 1] - 0.2, 44, 14 + (i * 4) % 8, i + 5, -1, sd=40 + i)
    bp.B = _B
    # Frost Peak far behind the tree (and its neighbours), so the town knows where the mountain is
    # (inside the night fog: Three's xmas_night fog ends at 320, so the peak sits at ~150 to still read in previews)
    mountain(root, "FrostPeak", 36, -150, 80, 125, "#6a7ab0")
    mountain(root, "PeakL", -150, -260, 100, 140, "#4a5a8e")
    mountain(root, "PeakR", 170, -270, 110, 160, "#4a5a8e")
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ Frost Peak slope (forest, lake shelf, climb, runway)
LAKE = (70.0, -10.0)
CLIMB = (-70.0, -10.0)


def slope(name="slope"):
    r6.reset()
    root = empty("sbx_slope")
    B("Snow", (320, 0.2, 154), (0, -0.1, -73), SNOW(), root, bevel=0.0)            # z -150..4 (the runway ramp starts at z 4)
    B("SnowE", (200, 0.2, 106), (60, -0.1, 57), SNOW(), root, bevel=0.0)           # z 4..110, x -40..160
    B("SnowW", (60, 0.2, 106), (-130, -0.1, 57), SNOW(), root, bevel=0.0)          # x -160..-100
    B("Valley", (500, 0.2, 400), (0, -34.1, 320), SNOW2(), root, bevel=0.0)        # below the ramp's foot
    B("Path", (5.0, 0.03, 74), (0, 0.012, -5), SNOW2(), root, bevel=0.0)
    rnd = random.Random(4)
    # forest round the path (dusk shots at the origin)
    n = 0
    for i in range(140):
        x = rnd.choice((-1, 1)) * rnd.uniform(5.5, 38)
        z = rnd.uniform(-60, 40)
        if abs(x - LAKE[0]) < 30 or abs(x - CLIMB[0]) < 30 or (x < -38 and z > 2):
            continue
        pine(root, f"Pine{n}", x, z, h=rnd.uniform(8, 15), r=rnd.uniform(2.4, 3.8))
        n += 1
    for i in range(30):
        mound(root, f"Drift{i}", rnd.choice((-1, 1)) * rnd.uniform(4.0, 30), rnd.uniform(-50, 36), rnd.uniform(1.0, 2.6))
    # the frozen lake shelf
    lx, lz = LAKE
    C("LakeIce", 16.0, 0.1, (lx, 0.0, lz), M("ice", "#bfe6f6", 0.12, 0.0, emit="#8fd8ff", es=0.25), root, segs=48, bevel=0.0)
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(2, 13)
        B(f"IceStreak{i}", (rnd.uniform(2, 5), 0.02, 0.18), (lx + math.sin(a) * d, 0.06, lz + math.cos(a) * d), M("ice_streak", "#e8f8ff", 0.1), root,
          bevel=0.0, rot=(0, 0, rnd.uniform(0, 180)))
    for i in range(26):
        a = 2 * math.pi * i / 26
        if abs(math.sin(a)) < 0.25 and math.cos(a) > 0:   # leave the front (+z) open for the camera
            continue
        mound(root, f"LakeBank{i}", lx + math.sin(a) * 17.2, lz + math.cos(a) * 17.2, rnd.uniform(1.6, 2.6))
    for i in range(30):
        a = rnd.uniform(math.pi * 0.55, math.pi * 1.45)
        d = rnd.uniform(20, 40)
        pine(root, f"LPine{i}", lx + math.sin(a) * d, lz + math.cos(a) * d, h=rnd.uniform(9, 15), r=rnd.uniform(2.6, 3.8))
    # the climb: a ledge under a cliff, boulders, the sit rock, the runway ramp falling away towards +z
    cx, cz = CLIMB
    rock = M("rock", "#6a7088", 0.95)
    rock2 = M("rock2", "#5a6078", 0.95)
    for i in range(9):  # cliff wall (stacked tilted slabs), snow on the shelves
        x = cx - 32 + i * 8 + rnd.uniform(-1, 1)
        h = rnd.uniform(26, 44)
        B(f"Cliff{i}", (9, h, 8), (x, h / 2 - 1, cz - 18 - rnd.uniform(0, 4)), rock if i % 2 else rock2, root, bevel=0.0, rot=(rnd.uniform(-6, 6), 0, rnd.uniform(-8, 8)))
        B(f"CliffSnow{i}", (8.6, 1.0, 3.2), (x, h * rnd.uniform(0.45, 0.8), cz - 13.6), SNOW(), root, bevel=0.0)
    for i in range(12):
        bx = cx + rnd.choice((-1, 1)) * rnd.uniform(7, 18)
        bz = cz + rnd.uniform(-10, 8)
        s = rnd.uniform(1.4, 3.0)
        B(f"Boulder{i}", (s * 1.4, s, s * 1.2), (bx, s / 2 - 0.2, bz), rock if i % 2 else rock2, root, bevel=0.3, rot=(0, 0, rnd.uniform(0, 90)))
        mound(root, f"BoulderSnow{i}", bx, bz, s * 0.6, y=s - 0.25, flat=0.4)
    B("SitRock", (3.2, 1.55, 2.4), (cx + 2.0, 0.775, cz - 4.0), rock2, root, bevel=0.35)
    B("SitRockSnow", (3.0, 0.12, 2.1), (cx + 2.0, 1.57, cz - 4.0), SNOW(), root, bevel=0.05)
    # runway ramp: from the ledge lip (z 4, y 0) down to (z 124, y -34)
    ang = math.degrees(math.atan2(34, 120))
    L = math.hypot(34, 120)
    B("Ramp", (60, 1.0, L + 2), (cx, -17 - 0.5 / math.cos(math.radians(ang)), cz + 14 + 60), SNOW(), root, bevel=0.0, rot=(ang, 0, 0))
    for i in range(18):  # pines either side of the ramp, stepping down
        u = rnd.uniform(0.05, 1.0)
        z = cz + 14 + u * 120
        y = -34 * u
        pine(root, f"RPine{i}", cx + rnd.choice((-1, 1)) * rnd.uniform(12, 27), z, h=rnd.uniform(9, 13), y0=y - 0.6)
    # mountains all round (the big one, Frost Peak, behind the cliff)
    mountain(root, "Summit", -60, -200, 120, 240, "#4a5a8e")
    for i in range(10):
        a = math.radians(-160 + i * 36 + rnd.uniform(-8, 8))
        d = rnd.uniform(200, 260)
        mountain(root, f"Mtn{i}", math.sin(a) * d, math.cos(a) * d - 20, rnd.uniform(60, 100), rnd.uniform(70, 140), ["#4a5a8e", "#3f4f80", "#55659a"][i % 3])
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ the peak top (herd, stuck sleigh, arrival)
def peak(name="peak"):
    r6.reset()
    root = empty("sbx_peak")
    C("Plateau", 44, 2.0, (0, -1.0, 0), SNOW(), root, segs=40, bevel=0.0)
    rnd = random.Random(6)
    rock = M("rock", "#6a7088", 0.95)
    for i in range(30):  # rocky rim with snow, open at the ramp (+z)
        a = 2 * math.pi * i / 30
        x, z = math.sin(a) * 43, math.cos(a) * 43
        if abs(x) < 16 and z > 0:
            continue
        s = rnd.uniform(2.5, 5)
        B(f"Rim{i}", (s * 1.6, s, s * 1.3), (x, s * 0.3, z), rock, root, bevel=0.3, rot=(0, 0, rnd.uniform(0, 90)))
        mound(root, f"RimSnow{i}", x, z, s * 0.7, y=s * 0.75, flat=0.4)
    for i in range(18):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(18, 38)
        x, z = math.sin(a) * d, math.cos(a) * d
        if abs(x) < 14 and z > 6:
            continue
        mound(root, f"Drift{i}", x, z, rnd.uniform(1.4, 3.0))
    # the drift the sleigh is stuck in
    for i, (dx, dz, r) in enumerate(((0, 2.6, 3.2), (-2.6, 2.2, 2.6), (2.8, 2.0, 2.4), (-3.5, -1.0, 2.2), (3.6, -0.8, 2.0))):
        mound(root, f"SleighDrift{i}", -8 + dx, -14 + dz, r, flat=0.45)
    # a summit cairn behind (rocks + snow)
    B("Cairn0", (6, 4, 5), (12, 2, -30), rock, root, bevel=0.5, rot=(0, 0, 20))
    B("Cairn1", (4, 3, 4), (12.6, 5.2, -30.2), rock, root, bevel=0.4, rot=(0, 0, -10))
    mound(root, "CairnSnow", 12.4, -30, 2.4, y=6.8, flat=0.5)
    # ramp from the lip (z 42) down to z 162, y -34
    ang = math.degrees(math.atan2(34, 120))
    L = math.hypot(34, 120)
    B("Ramp", (40, 1.0, L + 2), (0, -17 - 0.5 / math.cos(math.radians(ang)), 42 + 60), SNOW(), root, bevel=0.0, rot=(ang, 0, 0))
    for i in range(16):
        u = rnd.uniform(0.08, 1.0)
        pine(root, f"RPine{i}", rnd.choice((-1, 1)) * rnd.uniform(11, 19), 42 + u * 120, h=rnd.uniform(9, 13), y0=-34 * u - 0.6)
    # the world far below: lower peaks, and the town's lights in +z
    B("Below", (900, 0.2, 900), (0, -160, 0), M("below", "#2a3460", 0.95), root, bevel=0.0)
    for i in range(14):
        a = math.radians(i * (360 / 14) + rnd.uniform(-8, 8))
        d = rnd.uniform(170, 260)
        mountain(root, f"Mtn{i}", math.sin(a) * d, math.cos(a) * d, rnd.uniform(50, 80), rnd.uniform(90, 140), ["#4a5a8e", "#3f4f80", "#55659a"][i % 3], y0=-160)
    tl = M("townlight", "#ffd38a", 0.4, emit="#ffc060", es=5.0)
    tl2 = M("townlight2", "#ff8a6a", 0.4, emit="#ff6a4a", es=5.0)
    for i in range(70):
        x = rnd.uniform(-60, 60)
        z = rnd.uniform(240, 330)
        sphere(f"TownL{i}", rnd.uniform(0.7, 1.3), T(x, -158, z), tl if i % 4 else tl2, root, segs=6)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ porch corner (Christmas morning)
def porch(name="porch"):
    r6.reset()
    root = empty("sbx_porch")
    B("Yard", (140, 0.2, 140), (0, -0.1, 0), SNOW(), root, bevel=0.0)
    wood, wood2 = M("deck", "#b07a4a", 0.75), M("deck2", "#9a6a3e", 0.75)
    B("Deck", (14, 0.6, 8), (0, 0.3, -1), wood, root, bevel=0.04)
    for i in range(14):
        B(f"Board{i}", (0.05, 0.02, 8), (-6.5 + i, 0.605, -1), wood2, root, bevel=0.0)
    B("Step0", (4.0, 0.4, 1.0), (0, 0.2, 3.5), wood, root, bevel=0.04)
    B("Step1", (4.0, 0.2, 1.0), (0, 0.1, 4.5), wood, root, bevel=0.04)
    wall = M("siding", "#4f7aa0", 0.8)
    trim = M("trim_w", "#f4f1ea", 0.6)
    B("WallL", (5.5, 11, 0.6), (-4.25, 5.5, -5.3), wall, root, bevel=0.05)
    B("WallR", (5.5, 11, 0.6), (4.25, 5.5, -5.3), wall, root, bevel=0.05)
    B("WallTop", (3.0, 5.0, 0.6), (0, 8.5, -5.3), wall, root, bevel=0.05)
    for sx in (-1, 1):
        B(f"Skirt{sx}", (5.3, 0.5, 0.2), (sx * 4.35, 0.85, -4.92), M("siding_l", "#3f6588", 0.8), root, bevel=0.0)
    B("Door", (3.0, 5.4, 0.3), (0, 3.3, -5.4), M("door_red", "#a8323a", 0.55), root, bevel=0.06)
    for sx in (-1, 1):
        B(f"DoorTrim{sx}", (0.35, 5.8, 0.3), (sx * 1.7, 3.5, -4.9), trim, root, bevel=0.04)
    B("DoorTrimTop", (3.8, 0.35, 0.3), (0, 6.4, -4.9), trim, root, bevel=0.04)
    sphere("Knob", 0.16, T(1.0, 3.2, -5.15), GOLD(), root, segs=8)
    torus("DoorWreath", 0.85, 0.3, T(0, 4.6, -5.12), M("wreath", "#2e6e44", 0.8), root, rot=(90, 0, 0), segs=(18, 6))
    sphere("WreathBow", 0.25, T(0, 3.8, -5.0), M("bow_red", "#d42f3a", 0.5), root, segs=8)
    for sx in (-1, 1):  # windows with warm light inside
        B(f"Win{sx}", (2.6, 2.6, 0.2), (sx * 4.4, 4.2, -4.95), M("winlit", "#ffe2a8", 0.4, emit="#ffc870", es=1.4), root, bevel=0.0)
        B(f"WinF{sx}", (3.0, 3.0, 0.15), (sx * 4.4, 4.2, -5.0), trim, root, bevel=0.04)
        B(f"WinBarV{sx}", (0.12, 2.6, 0.06), (sx * 4.4, 4.2, -4.82), trim, root, bevel=0.0)
        B(f"WinBarH{sx}", (2.6, 0.12, 0.06), (sx * 4.4, 4.2, -4.82), trim, root, bevel=0.0)
        strand(root, f"WinLights{sx}", (sx * 4.4 - 1.6, 5.9, -4.75), (sx * 4.4 + 1.6, 5.9, -4.75), sag=0.25, step=0.5, r=0.1)
    # porch roof + posts + railing
    B("PorchRoof", (15, 0.5, 9), (0, 11.2, -1), wood2, root, bevel=0.05)
    B("PorchRoofSnow", (15.2, 0.6, 9.2), (0, 11.6, -1), SNOW(), root, bevel=0.1)
    for sx in (-1, 1):
        B(f"Post{sx}", (0.5, 10.4, 0.5), (sx * 6.6, 5.8, 2.6), trim, root, bevel=0.05)
        B(f"Rail{sx}", (4.4, 0.25, 0.3), (sx * 4.4, 2.6, 2.7), trim, root, bevel=0.03)
        for k in range(6):
            B(f"Baluster{sx}{k}", (0.14, 2.0, 0.14), (sx * (2.4 + k * 0.8), 1.6, 2.7), trim, root, bevel=0.0)
        strand(root, f"PorchLights{sx}", (sx * 6.6, 10.6, 2.6), (0, 10.4, 2.7), sag=0.6, step=0.6, r=0.11)
    # yard: shrubs with snow, fence, the street and houses across
    for sx in (-1, 1):
        for k in range(3):
            x = sx * (8.5 + k * 2.2)
            sphere(f"Shrub{sx}{k}", 1.3, T(x, 1.0, 1.0), M("shrub", "#2e6044", 0.85), root, segs=10)
            mound(root, f"ShrubSnow{sx}{k}", x, 1.0, 1.1, y=1.9, flat=0.5)
    for i in range(16):
        x = -24 + i * 3.2
        if abs(x) < 3:
            continue
        B(f"Fence{i}", (0.3, 2.2, 0.3), (x, 1.1, 12), trim, root, bevel=0.03)
        B(f"FenceCap{i}", (0.5, 0.3, 0.5), (x, 2.35, 12), SNOW(), root, bevel=0.06)
    B("FenceRail", (48, 0.25, 0.2), (0, 1.6, 12), trim, root, bevel=0.0)
    for i in range(6):
        x = -40 + i * 16
        bp.building(root, f"Opp{i}", x - 6.5, x + 6.5, 34, 10, 11 + (i % 3) * 2, ["#c9554a", "#4a7aa8", "#3f7a5a", "#b8864a"][i % 4], "#fff6e8", seed=60 + i, face=-1)
        B(f"OppRoof{i}", (13.8, 0.7, 10.8), (x, 12 + (i % 3) * 2 - 0.7, 39), SNOW(), root, bevel=0.0)
    for sx in (-1, 1):
        B(f"SideWall{sx}", (0.6, 11, 12), (sx * 7.2, 5.5, -11), wall, root, bevel=0.05)
    B("BackWall", (14.4, 11, 0.6), (0, 5.5, -16.8), wall, root, bevel=0.05)
    B("HouseRoof", (16, 0.8, 14), (0, 11.6, -11), M("roof", "#5a3a3a", 0.8), root, bevel=0.05)
    B("HouseRoofSnow", (16.2, 0.7, 14.2), (0, 12.2, -11), SNOW(), root, bevel=0.1)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ the reindeer (one model; Sprout = the same at size ~0.3)
def reindeer(root, bell=False, glow=False, wrap=False):
    """Adult reindeer facing +z, origin on the ground under the body; shoulder ~3.3, antler tips ~6.6 studs."""
    fur, fur2 = M("deer_fur", "#8a5a3a", 0.85), M("deer_dark", "#5e3c26", 0.85)
    cream = M("deer_cream", "#efe2c8", 0.85)
    hoof = M("hoof", "#2a2220", 0.6)
    if not wrap:
        B("DBody", (1.5, 1.6, 3.2), (0, 3.0, 0), fur, root, bevel=0.45)
        B("DBelly", (1.3, 0.5, 2.6), (0, 2.25, 0), cream, root, bevel=0.2)
        B("DTail", (0.5, 0.6, 0.4), (0, 3.4, -1.75), cream, root, bevel=0.15)
        for sx in (-1, 1):
            for sz in (-1, 1):
                B(f"DLeg{sx}{sz}", (0.42, 2.3, 0.45), (sx * 0.48, 1.25, sz * 1.15), fur2, root, bevel=0.12)
                B(f"DHoof{sx}{sz}", (0.48, 0.3, 0.52), (sx * 0.48, 0.15, sz * 1.15 + 0.04), hoof, root, bevel=0.08)
        B("DNeck", (0.8, 1.7, 0.9), (0, 4.1, 1.35), fur, root, bevel=0.3, rot=(28, 0, 0))
        B("DChest", (1.1, 0.9, 0.5), (0, 3.4, 1.55), cream, root, bevel=0.2)
    hy, hz = 4.9, 1.95
    B("DHead", (0.95, 0.95, 1.1), (0, hy, hz), fur, root, bevel=0.32)
    B("DSnout", (0.75, 0.62, 0.75), (0, hy - 0.2, hz + 0.75), cream, root, bevel=0.25)
    sphere("DNose", 0.17, T(0, hy - 0.05, hz + 1.12), M("nose", "#2a2220", 0.3), root, segs=10)
    eye = M("eye", "#141018", 0.15)
    for sx in (-1, 1):
        sphere(f"DEye{sx}", 0.16, T(sx * 0.4, hy + 0.12, hz + 0.42), eye, root, segs=10)
        sphere(f"DEyeHi{sx}", 0.05, T(sx * 0.45, hy + 0.2, hz + 0.55), M("eyehi", "#ffffff", 0.2, emit="#ffffff", es=0.5), root, segs=6)
        B(f"DEar{sx}", (0.5, 0.22, 0.3), (sx * 0.68, hy + 0.3, hz - 0.15), fur, root, bevel=0.08, rot=(0, -sx * 25, 0))
    am = M("antler_glow", "#bff8ff", 0.3, emit="#6afff0", es=3.5) if glow else M("antler", "#e0c9a0", 0.6)
    for sx in (-1, 1):  # antlers: a main beam bending out and up, three tines
        B(f"DAnt{sx}0", (0.16, 1.1, 0.16), (sx * 0.32, hy + 0.95, hz - 0.15), am, root, bevel=0.05, rot=(0, sx * 18, 0))
        B(f"DAnt{sx}1", (0.15, 1.0, 0.15), (sx * 0.62, hy + 1.75, hz - 0.3), am, root, bevel=0.05, rot=(-12, sx * 34, 0))
        B(f"DAnt{sx}2", (0.13, 0.7, 0.13), (sx * 0.95, hy + 2.35, hz - 0.45), am, root, bevel=0.05, rot=(-10, sx * 10, 0))
        B(f"DTine{sx}0", (0.12, 0.6, 0.12), (sx * 0.4, hy + 1.45, hz + 0.15), am, root, bevel=0.04, rot=(30, sx * 6, 0))
        B(f"DTine{sx}1", (0.11, 0.55, 0.11), (sx * 0.78, hy + 2.0, hz + 0.0), am, root, bevel=0.04, rot=(34, sx * 10, 0))
        B(f"DTine{sx}2", (0.1, 0.5, 0.1), (sx * 1.15, hy + 2.05, hz - 0.5), am, root, bevel=0.04, rot=(0, sx * 55, 0))
    if not wrap:  # collar with sleigh bells (adults) or one bell (Sprout)
        torus("DCollar", 0.55, 0.13, T(0, 3.85, 1.55), M("collar", "#b02a2a", 0.5), root, rot=(62, 0, 0), segs=(18, 6))
        bm = M("bell", "#f2c040", 0.25, 0.9)
        if bell:
            sphere("DBell", 0.3, T(0, 3.25, 1.95), bm, root, segs=10)
            sphere("DBellSlot", 0.08, T(0, 3.05, 2.2), M("bellslot", "#3a2a10", 0.5), root, segs=6)
        else:
            for k in (-1, 0, 1):
                sphere(f"DBell{k}", 0.16, T(k * 0.42, 3.45, 1.85 - abs(k) * 0.12), bm, root, segs=8)
    else:  # Sprout bundled in Blokko's red hoodie: a soft red bundle, the hood up round her head, a tiny bell
        red, red2 = M("hoodie_red", "#d23a2e", 0.8), M("hoodie_red_d", "#b83026", 0.8)
        sphere("WrapBody", 1.6, T(0, 3.0, 0.2), red, root, scale=(1.0, 1.25, 0.95), segs=14)
        torus("WrapHood", 0.75, 0.32, T(0, hy - 0.1, hz - 0.35), red2, root, rot=(70, 0, 0), segs=(18, 8))
        for sx in (-1, 1):
            B(f"WrapSleeve{sx}", (0.7, 0.7, 2.6), (sx * 0.9, 2.5, 0.9), red2, root, bevel=0.3, rot=(0, 0, sx * 20))
            C(f"WrapString{sx}", 0.06, 1.2, (sx * 0.3, 3.4, 1.75), M("hoodie_str", "#b82a20", 0.6), root, segs=6, bevel=0.0)
        sphere("DBell", 0.3, T(0, 2.9, 1.75), M("bell", "#f2c040", 0.25, 0.9), root, segs=10)


def sleigh(root):
    """Sleigh facing +z, origin under the runners; seat top y ~2.6; about 4.6 wide, 8 long."""
    body, body2 = M("sleigh_green", "#1f5a44", 0.45), M("sleigh_green_d", "#17463a", 0.5)
    gold, seat = GOLD(), M("seat", "#7a1e2a", 0.7)
    B("SBase", (4.2, 0.6, 6.6), (0, 1.6, -0.4), body2, root, bevel=0.15)
    for sx in (-1, 1):
        B(f"SSide{sx}", (0.35, 2.0, 6.4), (sx * 2.1, 2.6, -0.4), body, root, bevel=0.15)
        B(f"SSideTrim{sx}", (0.42, 0.2, 6.5), (sx * 2.1, 3.65, -0.4), gold, root, bevel=0.05)
        B(f"SRunner{sx}", (0.3, 0.3, 8.4), (sx * 1.8, 0.15, 0.0), gold, root, bevel=0.08)
        torus(f"SCurl{sx}", 1.0, 0.15, T(sx * 1.8, 1.15, 4.2), gold, root, rot=(0, 90, 0), segs=(20, 6))
        for k in (-1, 1):
            B(f"SStrut{sx}{k}", (0.25, 1.4, 0.25), (sx * 1.8, 0.8, k * 2.4), gold, root, bevel=0.05)
    B("SFront", (4.2, 1.6, 0.35), (0, 2.4, 2.75), body, root, bevel=0.12)
    torus("SFrontCurl", 1.1, 0.3, T(0, 3.2, 3.0), body, root, rot=(0, 90, 0), segs=(22, 8))
    B("SBack", (4.2, 3.6, 0.5), (0, 3.4, -3.4), body, root, bevel=0.2)
    B("SBackTrim", (4.3, 0.22, 0.6), (0, 5.25, -3.4), gold, root, bevel=0.05)
    B("SSeat", (3.6, 0.6, 2.4), (0, 2.25, -2.0), seat, root, bevel=0.2)
    B("SSeatBack", (3.6, 1.6, 0.5), (0, 3.0, -3.05), seat, root, bevel=0.2)
    # a sack of gifts behind the seat (shapes only)
    sphere("SSack", 1.4, T(0, 4.0, -4.6), M("sack", "#8a6a4a", 0.9), root, scale=(1.1, 0.9, 1.1), segs=12)
    ribbon_box(root, "SGiftA", 1.0, 0.9, 1.0, (-0.6, 4.8, -4.5), "#d42f3a", "#ffd34d", bevel=0.04)
    ribbon_box(root, "SGiftB", 0.8, 0.8, 0.8, (0.7, 4.9, -4.7), "#2f8a4a", "#f2f2f2", bevel=0.04)
    sphere("SLamp", 0.35, T(2.25, 4.1, 2.6), GOLDGLOW(), root, segs=10)


def driver(root):
    """The sleigh driver: a dark silhouette only (long coat, big shoulders, no face, no costume detail). Sits at the
    origin (hips), facing +z. His hat is a separate prop (driver_hat) so it can tip."""
    s = M("silhouette", "#151826", 0.9)
    B("DrBody", (2.4, 2.6, 1.6), (0, 1.3, 0), s, root, bevel=0.5)
    B("DrCoat", (2.6, 1.0, 2.6), (0, 0.1, 0.6), s, root, bevel=0.4)
    sphere("DrHead", 0.75, T(0, 3.2, 0.05), s, root, segs=12)
    sphere("DrBeard", 0.62, T(0, 2.75, 0.35), s, root, scale=(1.0, 0.8, 1.1), segs=10)
    for sx in (-1, 1):
        B(f"DrArm{sx}", (0.6, 0.6, 1.8), (sx * 1.2, 1.9, 0.7), s, root, bevel=0.25, rot=(-15, 0, 0))


def driver_hat(root):
    s = M("silhouette", "#151826", 0.9)
    C("HatBrim", 1.0, 0.12, (0, 0.06, 0), s, root, segs=20, bevel=0.03)
    C("HatCrown", 0.6, 0.85, (0, 0.5, 0), s, root, segs=18, bevel=0.06)
    C("HatBand", 0.62, 0.16, (0, 0.2, 0), M("hatband", "#3a2a2a", 0.7), root, segs=18, bevel=0.0)


def props(only=None):
    def big_present(root):
        ribbon_box(root, "Big", 3.2, 2.8, 3.2, (0, 0, 0), "#d42f3a", "#ffd34d", bevel=0.12)

    def theo_present(root):
        ribbon_box(root, "Big", 3.4, 2.6, 4.2, (0, 0, 0), "#2f6ad8", "#f2f2f2", bevel=0.12)

    def holes(root, nm, w, h, d, y0, r=0.08, grid=((-1.3, 0.9), (1.3, 0.9), (-1.3, -0.5), (1.3, -0.5)), m=None, rim=None):
        m = m or M("airhole", "#1a1410", 0.9)
        for face, (nx, nz) in enumerate(((0, 1), (1, 0), (-1, 0), (0, -1))):
            for k, (gu, gv) in enumerate(grid):
                u = gu * (w if nz else d) * 0.25
                v = y0 + h * 0.5 + gv * h * 0.22
                if nz:
                    px, pz = u, nz * (d / 2 + 0.005)
                    c = cyl(f"{nm}H{face}{k}", r, 0.03, T(px, v, pz), m, root, axis="Y", segs=10, bevel=0.0)
                else:
                    px, pz = nx * (w / 2 + 0.005), u
                    c = cyl(f"{nm}H{face}{k}", r, 0.03, T(px, v, pz), m, root, axis="X", segs=10, bevel=0.0)
        return c

    def small_box(root):
        """1.3 x 1.0 x 1.3 open kraft box (walls 0.07, no lid; small_lid sits on it at y 1.0), air holes on all four
        sides. Open, so Sprout can stand inside it with her head out."""
        kraft, inner = M("kraft", "#c99a5e", 0.8), M("kraft_in", "#8a6438", 0.9)
        t = 0.07
        B("SBFloor", (1.3, 0.08, 1.3), (0, 0.04, 0), kraft, root, bevel=0.0)
        B("SBFloorIn", (1.3 - 2 * t, 0.01, 1.3 - 2 * t), (0, 0.085, 0), inner, root, bevel=0.0)
        for sz in (-1, 1):
            B(f"SBWallZ{sz}", (1.3, 1.0, t), (0, 0.5, sz * (0.65 - t / 2)), kraft, root, bevel=0.0)
            B(f"SBWallX{sz}", (t, 1.0, 1.3 - 2 * t), (sz * (0.65 - t / 2), 0.5, 0), kraft, root, bevel=0.0)
            B(f"SBInZ{sz}", (1.3 - 2 * t, 0.98, 0.01), (0, 0.5, sz * (0.65 - t - 0.006)), inner, root, bevel=0.0)
            B(f"SBInX{sz}", (0.01, 0.98, 1.3 - 2 * t - 0.02), (sz * (0.65 - t - 0.006), 0.5, 0), inner, root, bevel=0.0)
        holes(root, "SB", 1.3, 1.0, 1.3, 0.0, r=0.07)

    def small_lid(root):
        kraft = M("kraft_lid", "#b8894f", 0.8)
        B("SL", (1.44, 0.3, 1.44), (0, 0.13, 0), kraft, root, bevel=0.04)
        tw = M("twine", "#7a2a2a", 0.7)
        B("SLTwX", (1.48, 0.32, 0.1), (0, 0.13, 0), tw, root, bevel=0.0)
        B("SLTwZ", (0.1, 0.32, 1.48), (0, 0.13, 0), tw, root, bevel=0.0)
        for sx in (-1, 1):
            torus(f"SLBow{sx}", 0.16, 0.05, T(sx * 0.15, 0.36, 0), tw, root, rot=(90, 0, 0), segs=(12, 5))

    def smoke_box(root):
        """The bigger Small Box: 3 x 2.6 x 3, lid on, glowing air holes, curls of smoke from the top holes."""
        kraft, kraft2 = M("kraft", "#c99a5e", 0.8), M("kraft_lid", "#b8894f", 0.8)
        B("XB", (3.0, 2.4, 3.0), (0, 1.2, 0), kraft, root, bevel=0.08)
        B("XL", (3.25, 0.5, 3.25), (0, 2.55, 0), kraft2, root, bevel=0.08)
        holes(root, "XB", 3.0, 2.4, 3.0, 0.0, r=0.15, m=M("airhole_hot", "#ff8a2a", 0.5, emit="#ff6a10", es=3.0))
        tw = M("twine", "#7a2a2a", 0.7)
        B("XTwX", (3.3, 2.82, 0.16), (0, 1.41, 0), tw, root, bevel=0.0)
        B("XTwZ", (0.16, 2.82, 3.3), (0, 1.41, 0), tw, root, bevel=0.0)
        sm = M("smoke", "#9aa0ac", 0.95)
        sm2 = M("smoke_l", "#c2c6ce", 0.95)
        rnd = random.Random(5)
        for j, (sx, sz) in enumerate(((-0.75, 1.6), (0.75, 1.6), (1.6, -0.5))):
            for k in range(6):
                y = 2.2 + k * 0.55
                sphere(f"Smoke{j}_{k}", 0.25 + k * 0.08, T(sx + math.sin(k * 1.3 + j) * 0.25 * k / 3 + (0.25 if sx > 1 else 0) * k / 3, y,
                                                         sz + (0.12 * k if sz > 0 else 0)), sm if k % 2 else sm2, root, segs=8)
        _ = rnd

    def note(root):
        """Folded note card (no words: a few scribble lines and a hoof print)."""
        B("Note", (0.9, 0.02, 0.62), (0, 0.01, 0), M("paper", "#f6efdc", 0.8), root, bevel=0.0)
        ink = M("ink", "#3a2a2a", 0.6)
        for i in range(4):
            B(f"NoteLine{i}", (0.6 - (i % 2) * 0.15, 0.01, 0.03), (-0.05, 0.025, -0.18 + i * 0.1), ink, root, bevel=0.0)
        for sx in (-1, 1):
            sphere(f"NoteHoof{sx}", 0.05, T(0.3 + sx * 0.04, 0.025, 0.2), ink, root, scale=(0.8, 1.2, 0.2), segs=6)

    def rocket_sled(root):
        """Rocket sled facing +z, origin under the runners; flat deck top y 0.93 from z -3.2 to 3.2 (riders sit on it:
        root y -0.4 local), low nose with headlights at the front, rocket on the back (z -3.9..-2.1)."""
        red, red2 = M("sled_red", "#e23b2f", 0.35, 0.2), M("sled_red_d", "#b82a22", 0.4)
        chrome = M("chrome", "#dfe6ee", 0.2, 1.0)
        B("RDeck", (2.2, 0.36, 6.4), (0, 0.75, 0), red, root, bevel=0.12)
        B("RNose", (2.2, 0.34, 1.0), (0, 0.72, 3.6), red2, root, bevel=0.15)
        for sx in (-1, 1):
            B(f"RRunner{sx}", (0.22, 0.2, 7.2), (sx * 0.9, 0.1, 0.2), chrome, root, bevel=0.06)
            torus(f"RCurl{sx}", 0.45, 0.1, T(sx * 0.9, 0.55, 3.8), chrome, root, rot=(0, 90, 0), segs=(16, 5))
            for k in (-1.8, 0.0, 1.8):
                B(f"RStrut{sx}{k}", (0.18, 0.55, 0.18), (sx * 0.9, 0.4, k), chrome, root, bevel=0.03)
            cyl(f"RLight{sx}", 0.17, 0.12, T(sx * 0.6, 0.72, 4.12), M("headlight", "#fffbe6", 0.2, emit="#fff2c0", es=8.0), root, axis="Y", segs=12, bevel=0.0)
            B(f"RFin{sx}", (0.1, 0.8, 0.9), (sx * 0.75, 1.5, -3.2), red2, root, bevel=0.05)
        cyl("RRocket", 0.45, 1.8, T(0, 1.38, -3.0), M("rocket_w", "#f2f2f2", 0.35), root, axis="Y", segs=14, bevel=0.05)
        cyl("RNozzle", 0.36, 0.4, T(0, 1.38, -4.1), chrome, root, axis="Y", segs=14, bevel=0.0)
        cone("RFlameX", 0.3, 0.02, 1.0, (0, 1.38, -4.75), M("flame", "#ffb040", 0.3, emit="#ff7a1a", es=6.0), root, segs=10).rotation_euler = (math.radians(-90), 0, 0)
        B("RStripe", (0.3, 0.02, 5.6), (0, 0.94, 0), M("stripe_w", "#ffffff", 0.4), root, bevel=0.0)

    def snow_bike(root):
        """Snow bike (a kid-size snowmobile) facing +z: ski in front, track at the back, seat top y 1.78 (rider root (0, 0.46, -1.2)
        local, legs clear the handlebar), headlight."""
        teal, dark = M("bike_teal", "#1fb8c8", 0.35, 0.2), M("bike_dark", "#22262e", 0.6)
        B("KBody", (1.5, 0.9, 3.6), (0, 1.0, 0.2), teal, root, bevel=0.25)
        B("KSeat", (1.1, 0.35, 1.8), (0, 1.6, -0.9), dark, root, bevel=0.12)
        B("KTrack", (1.2, 0.7, 2.4), (0, 0.4, -0.9), dark, root, bevel=0.2)
        B("KSki", (0.35, 0.12, 2.0), (0, 0.06, 2.0), M("chrome", "#dfe6ee", 0.2, 1.0), root, bevel=0.04)
        B("KSkiPost", (0.2, 0.8, 0.2), (0, 0.45, 1.8), dark, root, bevel=0.04)
        B("KBar", (1.6, 0.14, 0.14), (0, 2.1, 0.9), dark, root, bevel=0.04)
        B("KBarPost", (0.16, 0.6, 0.16), (0, 1.8, 0.95), dark, root, bevel=0.03)
        B("KWind", (1.1, 0.6, 0.1), (0, 1.8, 1.25), M("windscreen", "#9fd8ff", 0.1, emit="#6ac8ff", es=0.6), root, bevel=0.03, rot=(-25, 0, 0))
        cyl("KLight", 0.25, 0.12, T(0, 1.2, 2.05), M("headlight", "#fffbe6", 0.2, emit="#fff2c0", es=8.0), root, axis="Y", segs=12, bevel=0.0)
        B("KNeon", (1.55, 0.08, 3.0), (0, 0.55, 0.3), M("neon_cyan", "#6af6ff", 0.3, emit="#3ae8ff", es=5.0), root, bevel=0.0)

    def skate(root):
        """One glow skate worn on a leg (attach on LeftLeg / RightLeg): boot block + blade + neon strip. Origin = the
        boot's middle."""
        B("SkBoot", (0.62, 0.5, 0.86), (0, 0, 0.06), M("skate_w", "#f2f2f2", 0.4), root, bevel=0.1)
        B("SkBlade", (0.08, 0.22, 0.95), (0, -0.34, 0.06), M("chrome", "#dfe6ee", 0.2, 1.0), root, bevel=0.0)
        B("SkNeon", (0.66, 0.08, 0.9), (0, -0.2, 0.06), M("neon_pink", "#ff6ad8", 0.3, emit="#ff3ad0", es=6.0), root, bevel=0.0)

    def hoodie_folded(root):
        """Blokko's red hoodie folded on the porch, a tiny gold bell on the zipper pull. About 1.6 x 0.55 x 1.3."""
        red, red2 = M("hoodie_red", "#d23a2e", 0.8), M("hoodie_red_d", "#b83026", 0.8)
        B("HF0", (1.6, 0.28, 1.3), (0, 0.14, 0), red, root, bevel=0.12)
        B("HF1", (1.5, 0.26, 1.2), (0, 0.4, 0.02), red2, root, bevel=0.12)
        B("HFPocket", (0.9, 0.04, 0.4), (0, 0.54, 0.25), red2, root, bevel=0.02)
        C("HFZip", 0.03, 0.02, (0, 0.54, 0.0), M("zip", "#d9d6cf", 0.4, 0.6), root, segs=6, bevel=0.0)
        B("HFZipLine", (0.04, 0.02, 1.1), (0, 0.545, 0.0), M("zip", "#d9d6cf", 0.4, 0.6), root, bevel=0.0)
        sphere("HFBell", 0.13, T(0.0, 0.62, 0.55), M("bell", "#f2c040", 0.25, 0.9), root, segs=10)
        for sx in (-1, 1):
            C(f"HFString{sx}", 0.04, 0.02, (sx * 0.25, 0.55, 0.5), M("hoodie_str", "#b82a20", 0.6), root, segs=6, bevel=0.0)

    def rush(root, nm, n, r_in, r_out, size, col, emit, es, seed, hgt=80, flat=False):
        rnd = random.Random(seed)
        m = M(nm, col, 0.6, emit=emit, es=es)
        for i in range(n):
            a = rnd.uniform(0, 2 * math.pi)
            d = rnd.uniform(r_in, r_out)
            s = size * rnd.uniform(0.6, 1.3)
            B(f"{nm}{i}", (s, s, s * (0.3 if flat else 1)), (math.sin(a) * d, rnd.uniform(-hgt / 2, hgt / 2), math.cos(a) * d), m, root, bevel=0.0,
              rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)))

    def snow_rush(root):
        """Falling snow: a column of flakes (80 tall, radius 3..30) round the origin; key it downwards."""
        rush(root, "flake", 420, 3.0, 30.0, 0.16, "#ffffff", "#ffffff", 0.6, 21)

    def storm_rush(root):
        """Blizzard: a denser column of flakes, radius 2..24; key it down and sideways fast."""
        rush(root, "sflake", 1100, 1.5, 26.0, 0.2, "#eaf4ff", "#dfeeff", 0.9, 22)

    def gold_rush(root):
        """Snowing gold: glowing gold flakes (80 tall, radius 2..34)."""
        rush(root, "gflake", 420, 2.0, 34.0, 0.24, "#ffd36a", "#ffc23a", 4.0, 23, flat=True)

    def ice_crack(root):
        """Cracks running out from the origin, flat on the ice (glowing cyan from below). About 12 across."""
        dark = M("crackdark", "#1f3a5a", 0.9)
        glow = M("crackglow", "#e8fbff", 0.4, emit="#7ae8ff", es=3.0)
        rnd = random.Random(7)
        for b in range(6):
            a = b * math.pi / 3 + rnd.uniform(-0.3, 0.3)
            x = z = 0.0
            for i in range(5):
                a += rnd.uniform(-0.5, 0.5)
                L = rnd.uniform(0.8, 1.4)
                nx, nz = x + math.sin(a) * L, z + math.cos(a) * L
                ang = math.degrees(math.atan2(nx - x, nz - z))
                B(f"Ck{b}_{i}", (0.16, 0.03, L + 0.1), ((x + nx) / 2, 0.01, (z + nz) / 2), dark, root, bevel=0.0, rot=(0, 0, ang))
                B(f"CkG{b}_{i}", (0.07, 0.035, L + 0.05), ((x + nx) / 2, 0.012, (z + nz) / 2), glow, root, bevel=0.0, rot=(0, 0, ang))
                x, z = nx, nz

    def aurora(root):
        """Northern lights: wavy ribbons of thin glowing panels across the sky (about 260 wide, centred on the origin,
        bottom at y 0); place it far behind the action, e.g. pos [0, 60, -220]."""
        cols = [("#7affc8", "#3affa8"), ("#6ad8ff", "#3ab8ff"), ("#c08aff", "#a05aff")]
        for r_, (col, em) in enumerate(cols):
            m = M(f"aurora{r_}", col, 0.5, emit=em, es=2.2)
            for i in range(40):
                u = i / 39
                x = -130 + u * 260
                z = math.sin(u * 7 + r_) * 18 + r_ * 12
                h = 26 + 14 * math.sin(u * 11 + r_ * 2)
                B(f"Aur{r_}_{i}", (6.8, h, 0.4), (x, 10 + r_ * 10 + h / 2 + 6 * math.sin(u * 5 + r_), z), m, root, bevel=0.0,
                  rot=(0, 0, math.degrees(math.cos(u * 7 + r_) * 0.6)))

    def reindeer_p(root):
        reindeer(root)

    def sprout(root):
        reindeer(root, bell=True)

    def sprout_glow(root):
        reindeer(root, bell=True, glow=True)

    def sprout_wrap(root):
        reindeer(root, bell=True, wrap=True)

    def beacon(col):
        """A runway beacon the kids planted in the snow: a short pole and a glowing ball (about 2.6 tall)."""
        def fn(root):
            cyl("BcPole", 0.09, 2.2, T(0, 1.1, 0), M("bc_pole", "#2a2c36", 0.5), root, segs=8, bevel=0.0)
            sphere("BcBall", 0.32, T(0, 2.4, 0), M(f"bc_{col}", col, 0.3, emit=col, es=6.0), root, segs=12)
        return fn

    items = {"beacon_m": beacon("#ff4adc"), "beacon_c": beacon("#3ae8ff"), "beacon_g": beacon("#ffc040"), "big_present": big_present, "theo_present": theo_present, "small_box": small_box, "small_lid": small_lid, "smoke_box": smoke_box,
             "note": note, "rocket_sled": rocket_sled, "snow_bike": snow_bike, "skate": skate, "hoodie_folded": hoodie_folded,
             "snow_rush": snow_rush, "storm_rush": storm_rush, "gold_rush": gold_rush, "ice_crack": ice_crack,
             "reindeer": reindeer_p, "sprout": sprout, "sprout_glow": sprout_glow, "sprout_wrap": sprout_wrap,
             "sleigh": sleigh, "driver": driver, "driver_hat": driver_hat}
    for nm, fn in items.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = empty(nm)
        fn(root)
        r6.export(os.path.join(OUT, f"{nm}.glb"))


def blokko_tee():
    """Blokko with the hoodie off (he wrapped Sprout in it): the cast spec minus the hood garments, a long-sleeve tee."""
    import json
    import castlib
    spec = json.load(open(os.path.join(ROOT, "cast", "blokko.json")))
    spec["id"] = "blokko_tee"
    spec["build"]["garments"] = []
    spec["wear"]["top"] = {"style": "tee", "color": "#e9e4da", "trim": "#cfc8bb", "graphic": None}
    castlib.build(spec, os.path.join(OUT, "blokko_tee.glb"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    want = lambda k: not only or k in only  # noqa: E731
    if want("props"):
        props()
    elif only:
        props([k for k in only if k not in ("square", "slope", "peak", "porch", "cast")] or ["__none__"])
    for k, fn in (("square", square), ("slope", slope), ("peak", peak), ("porch", porch)):
        if want(k):
            fn()
    if want("cast"):
        blokko_tee()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:20s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.2f} MB")
