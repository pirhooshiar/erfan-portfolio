"""Sets + story props for "Forget at Ten" (Roblox style, original, no text, no logos).

    blender -b --factory-startup -P blender/build_forget.py                     # everything
    blender -b --factory-startup -P blender/build_forget.py -- square props     # only some
    (or bpyenv/bin/python blender/build_forget.py -- ...)

Built by REUSE (owner, Dec 22):
- square = the Honey Cup square (build_honey.square = the Gold Door square re-dressed) re-dressed again: the Honey Cup
  pavilion, the fog-bell tower and the Mayor's goat garden come out; in their place a round stone plaza for the clock tower
  (the clock tower itself is a PROP, forget/clock_tower, so the set stays under 2 MB and the tower can stand in the far
  background of other sets), a ring of benches + flower beds round it, birthday pennant garlands (plain colours), string
  lights criss-crossing the square, two lantern rows, a little band-stand, more planters (the cafe tables go too, for the 2 MB cap).
- woods = the Honey fog woods (build_honey.woods) re-dressed: a clearing for the treehouse (prop forget/treehouse) on the
  west side of the path, a pond with a dock, reeds, lily pads and stepping stones on the east side, fireflies (glowing
  dots), string lights on the fence, a picnic blanket.
- the bedroom is the Gold Door room (assets/ggd/room.glb, used as is); the porch is the Honey porch (honey/porch, as is);
  the pizza place is the Honey cafeteria (honey/cafeteria, as is); the bell is honey/bell.
New builds (2): the clock tower (prop) and the treehouse (prop).

Sets (assets/forget/<set>.glb): square, woods.
Props (assets/forget/<prop>.glb): clock_tower, clock_glow (11:58), clock_glow12 (midnight), treehouse, magic_circle, wave_ring, orb, knock_ring, page_glow,
  notebook_green, notebook_green_open, notebook_green_glow, notebook_red, notebook_red_open, notebook_red_glow, pen, dog,
  swim_ring, clipboard, pancakes, pizza, fishbowl, sleeping_bag, party_hat.

Conventions as build_honey.py: positions in THREE.JS coordinates through T(x, y, z); sets are built round the origin with
their own floor (shots: "ground": false). Props face +z, origin on the ground under their middle (hand props: the grip).

Square: plaza y 0. Clock tower (prop) at (0, 0, -14): base 7 x 7 (x -3.5..3.5, z -17.5..-10.5), stone ring plaza r 9;
clock faces centre y 25.6 (r 3.0) on all four sides (front face plane z -9.8); the bell hangs from (0, 34.4, -14)
(honey/bell at size 1.8 hangs ~4 down); belfry floor y 29.4; spire tip y 43.6. Benches ring r 11.5 round the tower.
Crowd area x -14..14, z -2..16 (as Honey). School behind (front wall z -38).
Woods: = Honey woods. Treehouse clearing centre (-15, 0, -14) (treehouse prop there, rotY 90 = its door faces +x, the
path); pond centre (14, 0, -16) r 6.5, water top y 0.06 (an actor at y -2.6 "floats": the floor hides his legs); dock
from (8.6, 0.5, -16) to (4.2, 0.5, -16), top y 0.5; picnic blanket (6, 0, -4).
Treehouse (prop, local, front +z): trunk at the origin (r 1.4); deck x -5..5, z -3.5..3.5, top y 8.2; hut x -4..1,
z -3..1 (front wall z 1.0), door centre (-1.5, 10.0, 1.05) (2.0 x 3.2); rope ladder on the front edge x 3.6, z 3.6.
Clock tower (prop, local): clock face centre (0, 25.6, 4.2) on +z (and the other three sides); clock_glow goes at
(0, 25.6, 4.28) in front of it.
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
from r6 import empty, mat, sphere, star, torus  # noqa: E402,F401
import build_p1v4 as bp  # noqa: E402  (town kit: building, tree, lamp, window_grid)
import build_sbx as bs  # noqa: E402  (pine, mound, cone, strand)
import build_honey as bh  # noqa: E402  (the square + woods re-dressed here)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "forget")
T, B, C = bp.T, bp.B, bp.C


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("fg_" + name, col, rough, metal, emit, es)


INK = lambda: M("ink", "#1b1c22", 0.6)  # noqa: E731
GOLD = lambda: M("gold", "#e9b23c", 0.3, 0.9)  # noqa: E731
GLOWGOLD = lambda: M("glowgold", "#ffe7a0", 0.3, emit="#ffd060", es=6.0)  # noqa: E731
GLOWCYAN = lambda: M("glowcyan", "#bffcff", 0.3, emit="#5af0ff", es=6.0)  # noqa: E731
STONE, STONE2 = (lambda: M("tower_stone", "#d9c7a4", 0.85)), (lambda: M("tower_stone2", "#b9a27c", 0.85))  # noqa: E731
COLS = ["#ff6a5a", "#ffd34d", "#3fb8a8", "#6a8ad8", "#ff9ae0", "#7ad86a", "#ffffff"]


def hooked(build_fn, dress_fn, out_name, root_name, strip=(), keep_out=()):
    """Run a build_honey set builder; before it exports, delete objects whose names start with `strip` (and objects whose
    origin lies in one of the keep_out circles (x, z, r) in three.js coords), add our dressing (dress_fn(root)), then
    export to assets/forget/<out_name>.glb."""
    orig = r6.export

    def hook(path, root_names=None):
        root = bpy.data.objects[root_name]
        kill = []
        for o in bpy.data.objects:
            if o == root:
                continue
            if strip and o.name.startswith(tuple(strip)):
                kill.append(o)
                continue
            if keep_out and o.type == "MESH" and max(o.dimensions) < 30:
                x, z = o.location.x, -o.location.y
                if any(math.hypot(x - cx, z - cz) < r for cx, cz, r in keep_out):
                    kill.append(o)
        for o in kill:
            bpy.data.objects.remove(o, do_unlink=True)
        dress_fn(root)
        orig(os.path.join(OUT, f"{out_name}.glb"), root_names)
    r6.export = hook
    try:
        build_fn(out_name)
    finally:
        r6.export = orig


def strand(root, nm, p0, p1, sag=0.6, step=1.2, cols=COLS, r=0.13, segs=6):
    """String of glowing bulbs between two three.js points (plain colours)."""
    n = max(3, int(math.dist(p0, p1) / step))
    for i in range(n + 1):
        u = i / n
        x, y, z = (p0[k] + (p1[k] - p0[k]) * u for k in range(3))
        y -= math.sin(u * math.pi) * sag
        c = cols[i % len(cols)]
        sphere(f"{nm}{i}", r, T(x, y, z), M("bulb_" + c.lstrip("#"), c, 0.3, emit=c, es=3.0), root, segs=segs)


def pennants(root, nm, p0, p1, n=None):
    n = n or max(6, int(math.dist(p0, p1) / 1.3))
    for i in range(n):
        u = (i + 0.5) / n
        x, y, z = (p0[k] + (p1[k] - p0[k]) * u for k in range(3))
        y -= math.sin(u * math.pi) * 0.8
        c = COLS[i % 6]
        r6.tri(f"{nm}{i}", 0.75, 0.95, 0.04, T(x, y, z), M("pen_" + c.lstrip("#"), c, 0.7), root,
               rot=(0, 0, math.degrees(math.atan2(-(p1[2] - p0[2]), p1[0] - p0[0]))))


# ------------------------------------------------------------------ square (the Honey square, re-dressed)
SQ_STRIP = ("Cup", "Comb", "Canopy", "HoneyPot", "WaterJug", "ClothHex", "Bell", "GPicket", "GRail", "GoatHouse", "GoatRoof", "GoatDoor",
            "Hay", "GoatBed", "GoatGrass", "MayorPole", "MayorFlag", "WinLitFar", "Cafe")


def dress_square(root):
    # round stone plaza for the clock tower, a ring of benches + flower beds, a low hedge ring
    C("TowerPlaza", 9.0, 0.06, (0, 0.03, -14), M("plaza_stone", "#d8cbb0", 0.8), root, segs=40, bevel=0.0)
    C("TowerPlazaIn", 6.4, 0.07, (0, 0.035, -14), M("plaza_stone2", "#c4b394", 0.8), root, segs=40, bevel=0.0)
    for k in range(10):
        a = 2 * math.pi * (k + 0.5) / 10
        x, z = math.sin(a) * 11.5, -14 + math.cos(a) * 11.5
        if z > -8 and abs(x) < 6:     # keep the front (camera side) open
            continue
        bh.bench(root, f"RingBench{k}", x, z, math.degrees(a) + 180)
    for k in range(8):
        a = 2 * math.pi * k / 8
        x, z = math.sin(a) * 9.6, -14 + math.cos(a) * 9.6
        if z > -8 and abs(x) < 7:
            continue
        bh.flower_box(root, f"RingBed{k}", x, 0.3, z, w=3.0, seed=50 + k)
    # string lights from the tower plaza out to the lamps (criss-cross over the crowd), pennants over the front
    for k, (p0, p1) in enumerate((((-14, 9.8, -2), (14, 9.8, -2)), ((-16, 9.8, 12), (16, 9.8, 12)), ((-14, 9.8, -2), (16, 9.8, 12)),
                                  ((14, 9.8, -2), (-16, 9.8, 12)))):
        strand(root, f"SqLights{k}_", p0, p1, sag=1.0, step=2.0, segs=5)
    pennants(root, "SqPen0_", (-16, 11.4, 6), (16, 11.4, 6))
    # lantern rows along the side buildings, bikes, planters with round shrubs, a little bandstand (left)
    for sx in (-1, 1):
        for k, z in enumerate((-30, -18, -6, 6, 18, 30)):
            x = sx * 37.5
            C(f"LanRowP{sx}{k}", 0.12, 3.6, (x, 1.8, z), M("iron", "#2f3640", 0.5, 0.5), root, segs=8, bevel=0.0)
            B(f"LanRowL{sx}{k}", (0.8, 1.0, 0.8), (x, 4.0, z), M("lantern_glow", "#ffe0a0", 0.3, emit="#ffb040", es=3.0), root, bevel=0.0)
    bx, bz = -26.0, 16.0
    C("BandFloor", 4.6, 0.8, (bx, 0.4, bz), M("band_floor", "#f4efe6", 0.6), root, segs=8)
    for k in range(8):
        a = 2 * math.pi * k / 8
        C(f"BandPost{k}", 0.18, 5.0, (bx + math.cos(a) * 4.2, 3.3, bz + math.sin(a) * 4.2), M("post_w", "#fff6e6", 0.6), root, segs=6, bevel=0.0)
    bs.cone("BandRoof", 5.4, 0.3, 2.6, (bx, 7.1, bz), M("band_roof", "#3fb8a8", 0.7), root, segs=8)
    sphere("BandTip", 0.4, T(bx, 8.6, bz), GLOWGOLD(), root, segs=8)
    strand(root, "BandLights", (bx - 4.2, 5.6, bz), (bx + 4.2, 5.6, bz), sag=0.3, step=0.9)
    for k, (x, z) in enumerate(((20, 16), (28, 22), (22, 28), (30, 30))):   # where the goat garden was: planters, shrubs, a tree
        B(f"GPlanter{k}", (3.0, 1.0, 3.0), (x, 0.5, z), bp.M("planter", "#b5a892", 0.7), root, bevel=0.15)
        sphere(f"GShrub{k}", 1.5, T(x, 1.9, z), M("shrub", ["#5fae4a", "#4f9e3e", "#6dbb52", "#3f8a4a"][k], 0.85), root, segs=10)
    bp.tree(root, "GTree", 25, 24, h=9, r=2.8, col="#5fae4a")


def square(name="square"):
    hooked(bh.square, dress_square, name, "honey_square", strip=SQ_STRIP)


# ------------------------------------------------------------------ woods (the Honey fog woods, re-dressed)
TH = (-15.0, -14.0)     # treehouse clearing
POND = (14.0, -16.0)
PR = 6.5


def dress_woods(root):
    # clearing floor (lighter moss) round the treehouse, the pond, the dock, reeds, lily pads, stepping stones
    C("Clearing", 9.0, 0.03, (TH[0], 0.015, TH[1]), M("moss_l", "#4f7a5a", 0.95), root, segs=24, bevel=0.0)
    px, pz = POND
    C("PondBank", PR + 1.0, 0.05, (px, 0.025, pz), M("mud_bank", "#5a4a3a", 0.9), root, segs=32, bevel=0.0)
    C("PondWater", PR, 0.06, (px, 0.06, pz), M("pond_water", "#2f8fb0", 0.08, 0.0, emit="#2a7aa8", es=0.35), root, segs=40, bevel=0.0)
    rnd = random.Random(9)
    for k in range(16):
        a = 2 * math.pi * k / 16 + rnd.uniform(-0.1, 0.1)
        if abs(math.degrees(a) - 270) < 18:   # dock side (west) stays open
            continue
        B(f"PondStone{k}", (1.0, 0.5, 0.8), (px + math.cos(a) * (PR + 0.5), 0.2, pz + math.sin(a) * (PR + 0.5)), M("stone_p", "#8a8f99", 0.9), root, bevel=0.2,
          rot=(0, 0, rnd.uniform(0, 90)))
    for k in range(7):    # lily pads + two pink flowers
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(1.5, PR - 1.2)
        x, z = px + math.cos(a) * r, pz + math.sin(a) * r
        C(f"Lily{k}", 0.55, 0.04, (x, 0.1, z), M("lily", "#4fbf5a", 0.7), root, segs=10, bevel=0.0)
        if k < 2:
            sphere(f"LilyFl{k}", 0.22, T(x + 0.1, 0.25, z), M("lilyfl", "#ff8ad0", 0.5, emit="#ff6ac0", es=0.8), root, segs=8)
    for k in range(18):   # reeds on the far bank
        a = math.radians(rnd.uniform(-60, 60))
        x, z = px + math.cos(a) * (PR + 0.3), pz + math.sin(a) * (PR + 0.3)
        h = rnd.uniform(1.2, 2.2)
        C(f"Reed{k}", 0.06, h, (x, h / 2, z), M("reed", "#6a9a4a", 0.8), root, segs=5, bevel=0.0)
        C(f"ReedTop{k}", 0.12, 0.4, (x, h, z), M("reedtop", "#6a4a2a", 0.8), root, segs=6, bevel=0.0)
    wood = M("dock_wood", "#a8754a", 0.75)
    for i in range(6):
        B(f"Dock{i}", (0.75, 0.2, 2.6), (px - PR - 1.6 + 0.78 * i + 2.2, 0.5, pz), wood, root, bevel=0.03)
    for i in range(4):
        C(f"DockPost{i}", 0.16, 1.4, (px - PR + 0.4 + (i // 2) * 3.0, 0.3, pz + (1 if i % 2 else -1) * 1.2), wood, root, segs=8)
    for k, (x, z) in enumerate(((px + 1.5, pz - PR - 2.4), (px - 1.0, pz - PR - 3.2))):
        C(f"Step{k}", 0.6, 0.2, (x, 0.1, z), M("stone_p", "#8a8f99", 0.9), root, segs=10)
    # fireflies (glowing dots, hung at different heights), string lights along the fence, a picnic blanket + basket
    ff = M("firefly", "#e8ff8a", 0.3, emit="#d8ff4a", es=5.0)
    for k in range(40):
        x, z = rnd.uniform(-30, 30), rnd.uniform(-40, 2)
        if abs(x) < 3.0:
            continue
        sphere(f"Firefly{k}", 0.09, T(x, rnd.uniform(1.0, 5.0), z), ff, root, segs=5)
    for sx in (-1, 1):
        strand(root, f"FenceStr{sx}", (sx * 3.4, 2.3, 7.0), (sx * 30.0, 2.3, 7.0), sag=0.3, step=1.6, r=0.11)
    B("Picnic", (3.4, 0.04, 3.0), (6.0, 0.03, -4.0), M("picnic_r", "#e05a5a", 0.8), root, bevel=0.0)
    for i in range(4):
        B(f"PicnicStripe{i}", (3.4, 0.05, 0.3), (6.0, 0.035, -5.2 + i * 0.8), M("picnic_w", "#ffffff", 0.8), root, bevel=0.0)
    B("Basket", (1.0, 0.7, 0.7), (6.8, 0.35, -3.4), M("basket", "#c99a52", 0.8), root, bevel=0.12)


def woods(name="woods"):
    hooked(bh.woods, dress_woods, name, "honey_woods", strip=("Fog",),
           keep_out=((TH[0], TH[1], 8.0), (POND[0], POND[1], PR + 2.6), (7.0, -4.0, 3.0)))


# ------------------------------------------------------------------ props
def props(only=None):
    def clock_face(root, nm, center, yaw):
        """Clock face (ticks + hands at 11:58, no numbers) centred at center, facing yaw (deg, 0 = +z)."""
        g = empty(nm)
        rim = GOLD()
        C(nm + "Back", 3.4, 0.3, (0, 0, -0.1), M("clock_back", "#2b3a5a", 0.6), g, segs=36).rotation_euler = (math.radians(90), 0, 0)
        C(nm + "Face", 3.0, 0.2, (0, 0, 0.05), M("clock_face", "#fff6dc", 0.5, emit="#ffe9b0", es=0.6), g, segs=36).rotation_euler = (math.radians(90), 0, 0)
        torus(nm + "Rim", 3.05, 0.16, T(0, 0, 0.15), rim, g, rot=(90, 0, 0), segs=(40, 6))
        for k in range(12):
            a = 2 * math.pi * k / 12
            L = 0.55 if k % 3 == 0 else 0.32
            B(nm + f"Tick{k}", (0.16 if k % 3 else 0.24, L, 0.06), (math.sin(a) * 2.55, math.cos(a) * 2.55, 0.17), INK(), g, bevel=0.0,
              rot=(0, math.degrees(a), 0))
        # 11:58: hour hand just short of 12 (-1 deg), minute hand at 58 min (-12 deg)
        for hn, L, w, ang in (("H", 1.5, 0.22, -1.0), ("Mn", 2.3, 0.14, -12.0)):
            a = math.radians(ang)
            B(nm + hn, (w, L, 0.06), (math.sin(a) * L / 2, math.cos(a) * L / 2, 0.24 + (0.03 if hn == "Mn" else 0)), INK(), g, bevel=0.0,
              rot=(0, ang, 0))
        sphere(nm + "Pin", 0.18, T(0, 0, 0.3), rim, g, segs=8)
        g.location = T(*center)
        g.rotation_euler = (0, 0, math.radians(yaw))
        g.parent = root

    def clock_tower(root):
        st, st2 = STONE(), STONE2()
        B("TwStep0", (11, 0.5, 11), (0, 0.25, 0), st2, root, bevel=0.05)
        B("TwStep1", (9.4, 0.5, 9.4), (0, 0.75, 0), st, root, bevel=0.05)
        B("TwShaft", (7.0, 21.5, 7.0), (0, 11.75, 0), st, root, bevel=0.1)
        for sx in (-1, 1):
            for sz in (-1, 1):
                B(f"TwPil{sx}{sz}", (1.1, 21.5, 1.1), (sx * 3.4, 11.75, sz * 3.4), st2, root, bevel=0.08)
        for k in range(4):
            B(f"TwBand{k}", (7.5, 0.45, 7.5), (0, 5.5 + k * 4.4, 0), st2, root, bevel=0.05)
        B("TwDoorArch", (3.2, 5.2, 0.3), (0, 3.6, 3.55), st2, root, bevel=0.05)
        B("TwDoor", (2.4, 4.4, 0.3), (0, 3.2, 3.65), M("door_wood", "#6b4630", 0.7), root, bevel=0.04)
        sphere("TwDoorKnob", 0.16, T(0.7, 3.2, 3.85), GOLD(), root, segs=8)
        lit = M("tw_win", "#ffe2a8", 0.4, emit="#ffc870", es=1.8)
        for side in range(4):
            for k in range(3):
                a = math.radians(90 * side)
                y = 9.0 + k * 4.4
                B(f"TwWin{side}{k}", (0.9, 2.0, 0.2), (math.sin(a) * 3.55, y, math.cos(a) * 3.55), lit, root, bevel=0.0, rot=(0, 0, 90 * side))
        # clock stage, four faces, cornices
        B("TwClock", (8.4, 7.0, 8.4), (0, 25.6, 0), st, root, bevel=0.1)
        B("TwCorniceL", (9.0, 0.6, 9.0), (0, 22.2, 0), st2, root, bevel=0.06)
        B("TwCorniceH", (9.2, 0.7, 9.2), (0, 29.2, 0), st2, root, bevel=0.06)
        B("TwGlowBand", (9.3, 0.22, 9.3), (0, 29.65, 0), M("tw_glowband", "#fff1c0", 0.3, emit="#ffc84a", es=3.5), root, bevel=0.0)
        for side in range(4):
            a = math.radians(90 * side)
            clock_face(root, f"TwFace{side}", (math.sin(a) * 4.22, 25.6, math.cos(a) * 4.22), 90 * side)
        # open belfry: corner pillars, arches (beams), a bell beam, the floor; roof + spire + glowing finial
        B("TwBelfryFloor", (8.0, 0.4, 8.0), (0, 29.6, 0), st2, root, bevel=0.05)
        for sx in (-1, 1):
            for sz in (-1, 1):
                B(f"TwBelPil{sx}{sz}", (1.4, 5.6, 1.4), (sx * 3.3, 32.6, sz * 3.3), st, root, bevel=0.08)
        for side in range(4):
            a = math.radians(90 * side)
            B(f"TwArch{side}", (7.0, 0.9, 0.9), (math.sin(a) * 3.3, 35.0, math.cos(a) * 3.3), st2, root, bevel=0.06, rot=(0, 0, 90 * side))
        B("TwBellBeam", (6.4, 0.45, 0.45), (0, 34.6, 0), M("beam", "#6b4630", 0.7), root, bevel=0.03)
        B("TwRoof", (9.6, 0.8, 9.6), (0, 35.8, 0), st2, root, bevel=0.08)
        bs.cone("TwSpire", 5.0, 0.25, 7.2, (0, 39.8, 0), M("spire", "#3a5aa8", 0.55), root, segs=4)
        for k in range(4):   # spire trim bands
            bs.cone(f"TwSpireBand{k}", 4.2 - k * 0.9, 4.0 - k * 0.9, 0.25, (0, 37.4 + k * 1.5, 0), GOLD(), root, segs=4)
        C("TwTipPole", 0.12, 1.6, (0, 44.0, 0), GOLD(), root, segs=8)
        star("TwTipStar", 0.75, 0.32, 0.2, T(0, 45.2, 0), GLOWGOLD(), root, rot=(90, 0, 0))
        for side in range(4):  # little gold balls on the roof corners
            a = math.radians(45 + 90 * side)
            sphere(f"TwRoofBall{side}", 0.4, T(math.sin(a) * 6.2, 36.6, math.cos(a) * 6.2), GOLD(), root, segs=8)
        # string lights hanging from the belfry down to the plaza corners (festive, read at night)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            p0 = (math.sin(a) * 4.6, 29.0, math.cos(a) * 4.6)
            p1 = (math.sin(a) * 9.2, 6.0, math.cos(a) * 9.2)
            strand(root, f"TwStr{k}_", p0, p1, sag=0.0, step=1.3, r=0.16)
            C(f"TwStrPole{k}", 0.14, 6.0, (p1[0], 3.0, p1[2]), M("iron", "#2f3640", 0.5, 0.5), root, segs=8)

    def clock_glow(root, hands=(-1.0, -12.0)):
        """The clock face lit up (11:58 by default; clock_glow12 = midnight, both hands straight up)."""
        C("CgDisc", 3.05, 0.12, (0, 0, 0.0), M("cg", "#fffbe6", 0.3, emit="#ffe9a0", es=9.0), root, segs=36).rotation_euler = (math.radians(90), 0, 0)
        torus("CgHalo", 3.5, 0.18, T(0, 0, 0.05), M("cg_halo", "#fff1c0", 0.3, emit="#ffc84a", es=7.0), root, rot=(90, 0, 0), segs=(44, 6))
        for k in range(12):  # dark ticks stay readable over the glow
            a = 2 * math.pi * k / 12
            B(f"CgTick{k}", (0.2, 0.45, 0.04), (math.sin(a) * 2.55, math.cos(a) * 2.55, 0.1), INK(), root, bevel=0.0, rot=(0, math.degrees(a), 0))
        for hn, L, w, ang in (("H", 1.5, 0.22, hands[0]), ("Mn", 2.3, 0.14, hands[1])):
            a = math.radians(ang)
            B("Cg" + hn, (w, L, 0.05), (math.sin(a) * L / 2, math.cos(a) * L / 2, 0.14), INK(), root, bevel=0.0, rot=(0, ang, 0))

    def treehouse(root):
        bark = M("bark", "#6a4a32", 0.9)
        C("ThTrunk", 1.4, 16.0, (0, 8.0, 0), bark, root, segs=14, r2=1.1)
        for k in range(5):   # roots
            a = 2 * math.pi * k / 5
            B(f"ThRoot{k}", (0.7, 0.7, 2.6), (math.sin(a) * 1.6, 0.3, math.cos(a) * 1.6), bark, root, bevel=0.25, rot=(0, 0, math.degrees(a)))
        plank, plank2 = M("plank", "#c08a52", 0.75), M("plank2", "#a8754a", 0.75)
        B("ThDeck", (10.0, 0.4, 7.0), (0, 8.0, 0), plank2, root, bevel=0.05)
        for i in range(10):
            B(f"ThDeckLine{i}", (0.05, 0.02, 7.0), (-4.5 + i, 8.21, 0), M("plankline", "#7a5232", 0.8), root, bevel=0.0)
        for sx in (-1, 1):   # diagonal braces to the trunk
            B(f"ThBrace{sx}", (0.4, 5.0, 0.4), (sx * 2.4, 5.8, 0), plank2, root, bevel=0.05, rot=(0, sx * 40, 0))
            B(f"ThBraceZ{sx}", (0.4, 5.0, 0.4), (0, 5.8, sx * 2.0), plank2, root, bevel=0.05, rot=(sx * -40, 0, 0))
        # railing on the left / back / right edges (front stays open by the door + the ladder gap)
        rail = M("rail", "#e8d2a8", 0.7)
        for k in range(11):
            x = -5 + k
            B(f"ThRailB{k}", (0.18, 1.4, 0.18), (x, 8.9, -3.4), rail, root, bevel=0.03)
        for k in range(7):
            z = -3 + k
            for sx in (-1, 1):
                B(f"ThRailS{sx}{k}", (0.18, 1.4, 0.18), (sx * 4.9, 8.9, z), rail, root, bevel=0.03)
        B("ThRailTopB", (10.0, 0.2, 0.25), (0, 9.6, -3.4), rail, root, bevel=0.03)
        for sx in (-1, 1):
            B(f"ThRailTopS{sx}", (0.25, 0.2, 7.0), (sx * 4.9, 9.6, 0), rail, root, bevel=0.03)
        # the hut: plank walls, a round window, the door (front, z 1.0), a red gable roof, a flag
        hx, hz = -1.5, -1.0
        walls = M("hut", "#d89a5a", 0.75)
        B("ThHutBack", (5.0, 4.0, 0.3), (hx, 10.2, -2.85), walls, root, bevel=0.04)
        for sx in (-1, 1):
            B(f"ThHutSide{sx}", (0.3, 4.0, 4.0), (hx + sx * 2.35, 10.2, hz), walls, root, bevel=0.04)
        B("ThHutFrontL", (1.5, 4.0, 0.3), (hx - 1.75, 10.2, 0.85), walls, root, bevel=0.04)
        B("ThHutFrontR", (1.5, 4.0, 0.3), (hx + 1.75, 10.2, 0.85), walls, root, bevel=0.04)
        B("ThHutFrontT", (2.0, 0.8, 0.3), (hx, 11.8, 0.85), walls, root, bevel=0.04)
        for k in range(5):
            B(f"ThHutLine{k}", (5.02, 0.05, 0.02), (hx, 8.8 + k * 0.8, 1.02), M("plankline", "#7a5232", 0.8), root, bevel=0.0)
        B("ThDoor", (2.0, 3.2, 0.2), (hx, 9.8, 0.95), M("th_door", "#3fb8a8", 0.6), root, bevel=0.05)
        sphere("ThDoorKnob", 0.13, T(hx + 0.65, 9.8, 1.1), GOLD(), root, segs=8)
        torus("ThWin", 0.55, 0.1, T(hx - 2.36, 10.6, hz), M("rail", "#e8d2a8", 0.7), root, rot=(0, 90, 0), segs=(20, 5))
        C("ThWinGlass", 0.5, 0.06, (hx - 2.38, 10.6, hz), M("th_winlit", "#ffe2a8", 0.4, emit="#ffc870", es=1.6), root, segs=16, bevel=0.0).rotation_euler = (0, math.radians(90), 0)
        roof = M("th_roof", "#d8402a", 0.7)
        for sx in (-1, 1):
            B(f"ThRoof{sx}", (3.4, 0.3, 5.0), (hx + sx * 1.35, 13.0, hz), roof, root, bevel=0.05, rot=(0, sx * -35, 0))
        C("ThFlagPole", 0.07, 2.4, (hx, 15.0, hz), M("iron", "#2f3640", 0.5, 0.5), root, segs=6)
        r6.tri("ThFlag", 1.0, 0.7, 0.04, T(hx + 0.55, 15.7, hz), M("flag_y", "#ffd34d", 0.7), root, rot=(0, 0, 0))
        # string lights along the roof edges + the deck rail
        strand(root, "ThStrA", (hx - 2.6, 11.9, 1.2), (hx + 2.6, 11.9, 1.2), sag=0.25, step=0.7, r=0.1)
        strand(root, "ThStrB", (-4.9, 9.8, -3.3), (-4.9, 9.8, 3.4), sag=0.3, step=0.9, r=0.1)
        strand(root, "ThStrC", (4.9, 9.8, -3.3), (4.9, 9.8, 3.4), sag=0.3, step=0.9, r=0.1)
        # rope ladder down the front-right edge
        rope = M("rope", "#d8c08a", 0.9)
        for sx in (-1, 1):
            C(f"ThRope{sx}", 0.07, 8.0, (3.6 + sx * 0.55, 4.0, 3.6), rope, root, segs=6, bevel=0.0)
        for k in range(10):
            B(f"ThRung{k}", (1.2, 0.14, 0.2), (3.6, 0.6 + k * 0.78, 3.6), plank2, root, bevel=0.03)
        # leafy crown over the hut (left + back, never in front of the door)
        lv = [M("leaf_th1", "#4f9e3e", 0.85), M("leaf_th2", "#5fae4a", 0.85), M("leaf_th3", "#3f8a4a", 0.85)]
        for k, (x, y, z, r) in enumerate(((0.5, 17.5, -2.5, 4.4), (-4.0, 16.0, -3.0, 3.4), (4.2, 16.4, -2.6, 3.2), (1.0, 19.6, -4.0, 3.0), (-2.6, 18.8, -5.0, 3.2))):
            sphere(f"ThLeaf{k}", r, T(x, y, z), lv[k % 3], root, segs=12)
        # a swing on the right branch
        B("ThBranch", (5.0, 0.6, 0.6), (6.5, 13.0, -1.0), bark, root, bevel=0.15, rot=(0, -8, 0))
        for dz in (-0.5, 0.5):
            C(f"ThSwingRope{dz}", 0.05, 8.6, (7.6, 8.7, -1.0 + dz), rope, root, segs=6, bevel=0.0)
        B("ThSwingSeat", (0.6, 0.18, 1.4), (7.6, 4.4, -1.0), M("th_door", "#3fb8a8", 0.6), root, bevel=0.04)

    def magic_circle(root):
        """Glowing ground circle (radius 1 at size 1): three rings, a six-point star of two triangles, 12 dots, 6 little
        diamonds. Flat on y 0.02, gold + cyan. Kid-safe 'birthday magic', no runes or letters."""
        g1, g2 = GLOWGOLD(), GLOWCYAN()
        torus("McR0", 1.0, 0.025, T(0, 0.02, 0), g1, root, segs=(72, 4))
        torus("McR1", 0.86, 0.015, T(0, 0.02, 0), g2, root, segs=(64, 4))
        torus("McR2", 0.42, 0.02, T(0, 0.02, 0), g1, root, segs=(40, 4))
        for tri_ in range(2):
            for k in range(3):
                a0 = math.radians(tri_ * 60 + k * 120)
                a1 = math.radians(tri_ * 60 + (k + 1) * 120)
                x0, z0, x1, z1 = math.sin(a0) * 0.84, math.cos(a0) * 0.84, math.sin(a1) * 0.84, math.cos(a1) * 0.84
                L = math.hypot(x1 - x0, z1 - z0)
                B(f"McT{tri_}{k}", (L, 0.02, 0.03), ((x0 + x1) / 2, 0.02, (z0 + z1) / 2), g2 if tri_ else g1, root, bevel=0.0,
                  rot=(0, 0, math.degrees(math.atan2(-(z1 - z0), x1 - x0))))
        for k in range(12):
            a = 2 * math.pi * k / 12
            sphere(f"McDot{k}", 0.035, T(math.sin(a) * 0.93, 0.03, math.cos(a) * 0.93), g1, root, segs=6)
        for k in range(6):
            a = 2 * math.pi * (k + 0.5) / 6
            B(f"McDia{k}", (0.07, 0.02, 0.07), (math.sin(a) * 0.62, 0.025, math.cos(a) * 0.62), g2, root, bevel=0.0, rot=(0, 0, 45))

    def wave_ring(root):
        torus("WrRing", 1.0, 0.03, T(0, 0, 0), M("wave", "#fff6d0", 0.3, emit="#ffe08a", es=9.0), root, segs=(96, 6))
        torus("WrRing2", 0.96, 0.012, T(0, 0, 0), M("wave2", "#e8ffff", 0.3, emit="#9af6ff", es=7.0), root, segs=(96, 4))

    def orb(root):
        """A memory: a warm glowing orb with a white core, a thin halo ring and two tiny sparkles. ~0.9 across at size 1."""
        sphere("OrbCore", 0.22, T(0, 0, 0), M("orb_core", "#ffffff", 0.3, emit="#fffbe6", es=12.0), root, segs=12)
        sphere("OrbGlow", 0.42, T(0, 0, 0), M("orb", "#ffe7a0", 0.3, emit="#ffc84a", es=5.0), root, segs=14)
        torus("OrbHalo", 0.62, 0.025, T(0, 0, 0), M("orb_halo", "#fff1c0", 0.3, emit="#ffd060", es=6.0), root, rot=(70, 0, 20), segs=(36, 4))
        for k, (x, y, z) in enumerate(((0.62, 0.3, 0.1), (-0.5, -0.36, 0.2))):
            sphere(f"OrbSpark{k}", 0.06, T(x, y, z), M("orb_core", "#ffffff", 0.3, emit="#fffbe6", es=12.0), root, segs=6)

    def knock_ring(root):
        torus("KrRing", 0.5, 0.05, T(0, 0, 0), M("knock", "#d8fff4", 0.3, emit="#5affd8", es=8.0), root, rot=(90, 0, 0), segs=(40, 5))
        torus("KrRing2", 0.36, 0.025, T(0, 0, 0), M("knock2", "#ffffff", 0.3, emit="#bffff0", es=8.0), root, rot=(90, 0, 0), segs=(32, 4))

    def page_lines(root, nm, x0, w, y, z0, n=7, seed=0, ink="#2a3550", doodle=False):
        """Handwriting as plain ink strokes (no letters): n lines of random length on a page whose top-left is (x0, z0)."""
        rnd = random.Random(seed)
        im = M("ink_" + ink.lstrip("#"), ink, 0.6)
        for i in range(n):
            L = w * rnd.uniform(0.55, 0.9)
            B(f"{nm}Ln{i}", (L, 0.012, 0.035), (x0 + L / 2 + 0.08, y, z0 + 0.16 + i * 0.15), im, root, bevel=0.0)
        if doodle:   # a tiny blocky head (two dot eyes, a smile) in the corner
            B(f"{nm}DdHead", (0.24, 0.012, 0.24), (x0 + w - 0.22, y + 0.001, z0 + 0.95), M("doodle", "#e04a3a", 0.6), root, bevel=0.0)

    def notebook(col, state="closed"):
        def fn(root):
            cov = M("nb_" + col.lstrip("#"), col, 0.6)
            page = M("nb_page", "#fff8e8", 0.8) if state != "glow" else M("nb_page_glow", "#fff6d8", 0.4, emit="#ffe3a0", es=2.6)
            if state == "closed":
                B("NbCover", (0.9, 0.14, 1.2), (0, 0.07, 0), cov, root, bevel=0.03)
                B("NbPages", (0.84, 0.1, 1.14), (0.03, 0.07, 0), M("nb_page", "#fff8e8", 0.8), root, bevel=0.0)
                B("NbBand", (0.92, 0.15, 0.06), (0, 0.075, 0.42), M("nb_band", "#1b1c22", 0.6), root, bevel=0.0)
                B("NbSpine", (0.08, 0.16, 1.2), (-0.44, 0.08, 0), M("nb_spine_" + col.lstrip("#"), col, 0.5), root, bevel=0.02)
                star("NbStar", 0.14, 0.06, 0.02, T(0.1, 0.15, -0.2), M("nb_star", "#ffd34d", 0.5), root, rot=(0, 0, 0))
                return
            for sx in (-1, 1):   # open: two covers + two pages, a slight V
                B(f"NbCover{sx}", (0.9, 0.06, 1.2), (sx * 0.46, 0.03, 0), cov, root, bevel=0.02, rot=(0, sx * -4, 0))
                B(f"NbPage{sx}", (0.84, 0.06, 1.12), (sx * 0.45, 0.08, 0), page, root, bevel=0.0, rot=(0, sx * -4, 0))
                page_lines(root, f"Nb{sx}", sx * 0.45 - 0.42, 0.84, 0.115 + 0.02 * (sx > 0), -0.56, n=7, seed=3 + sx + (7 if col != "#3fae5a" else 0),
                           doodle=(sx > 0))
            B("NbSpineO", (0.06, 0.08, 1.2), (0, 0.06, 0), M("nb_spine_" + col.lstrip("#"), col, 0.5), root, bevel=0.0)
        return fn

    def page_glow(root):
        B("PgPage", (0.84, 0.02, 1.12), (0, 0, 0), M("nb_page_glow", "#fff6d8", 0.4, emit="#ffe3a0", es=3.2), root, bevel=0.0)
        page_lines(root, "Pg", -0.42, 0.84, 0.012, -0.56, n=7, seed=21)

    def pen(root):
        C("PenBody", 0.05, 0.9, (0, 0.45, 0), M("pen", "#3a6ad8", 0.4), root, segs=8, bevel=0.0)
        C("PenTip", 0.05, 0.12, (0, 0.03, 0), M("pen_tip", "#d8d8dc", 0.3, 0.8), root, segs=8, bevel=0.0, r2=0.01)
        C("PenCap", 0.06, 0.2, (0, 0.82, 0), M("pen_cap", "#1b1c22", 0.5), root, segs=8, bevel=0.0)

    def dog(root):
        """Kai's dog: a blocky tan puppy (Roblox pet), big shiny eyes, floppy ears, red collar, tail up. ~2.4 long, ~2.3 tall."""
        fur, fur2, dark = M("dog_fur", "#c98a4a", 0.85), M("dog_fur2", "#f2dcb8", 0.85), M("dog_dark", "#5a3a22", 0.8)
        B("DogBody", (1.1, 1.0, 1.9), (0, 1.25, -0.1), fur, root, bevel=0.2)
        B("DogBelly", (0.9, 0.3, 1.5), (0, 0.85, -0.1), fur2, root, bevel=0.12)
        for sx in (-1, 1):
            for sz in (-1, 1):
                B(f"DogLeg{sx}{sz}", (0.36, 0.8, 0.36), (sx * 0.35, 0.4, -0.1 + sz * 0.65), fur, root, bevel=0.1)
                B(f"DogPaw{sx}{sz}", (0.4, 0.16, 0.46), (sx * 0.35, 0.08, -0.06 + sz * 0.65), fur2, root, bevel=0.06)
        B("DogHead", (1.05, 1.0, 1.0), (0, 2.05, 0.85), fur, root, bevel=0.22)
        B("DogSnout", (0.62, 0.44, 0.5), (0, 1.82, 1.42), fur2, root, bevel=0.14)
        sphere("DogNose", 0.13, T(0, 1.98, 1.68), INK(), root, segs=8)
        B("DogTongue", (0.2, 0.06, 0.22), (0, 1.6, 1.6), M("dog_tongue", "#ff6a8a", 0.5), root, bevel=0.03, rot=(-20, 0, 0))
        for sx in (-1, 1):
            sphere(f"DogEye{sx}", 0.14, T(sx * 0.24, 2.18, 1.34), INK(), root, segs=10)
            sphere(f"DogGlint{sx}", 0.05, T(sx * 0.24 - 0.04, 2.24, 1.46), M("glint", "#ffffff", 0.2, emit="#ffffff", es=2.0), root, segs=6)
            B(f"DogBrow{sx}", (0.24, 0.06, 0.05), (sx * 0.24, 2.4, 1.36), dark, root, bevel=0.0, rot=(0, sx * -18, 0))  # puppy-eyes brows
            B(f"DogEar{sx}", (0.22, 0.75, 0.5), (sx * 0.6, 1.9, 0.75), dark, root, bevel=0.1, rot=(0, sx * 12, 0))
        B("DogCollar", (1.12, 0.16, 1.02), (0, 1.58, 0.78), M("dog_collar", "#e8352c", 0.5), root, bevel=0.05)
        sphere("DogTag", 0.12, T(0, 1.42, 1.32), GOLD(), root, segs=8)
        B("DogTail", (0.2, 0.8, 0.2), (0, 1.95, -1.2), fur, root, bevel=0.08, rot=(-35, 0, 0))

    def swim_ring(root):
        torus("SrRing", 1.25, 0.36, T(0, 0, 0), M("ring_red", "#e8352c", 0.4), root, segs=(36, 12))
        for k in range(4):
            a = 2 * math.pi * k / 4 + math.pi / 4
            B(f"SrBand{k}", (0.32, 0.76, 0.78), (math.sin(a) * 1.25, 0, math.cos(a) * 1.25), M("ring_white", "#ffffff", 0.4), root, bevel=0.3,
              rot=(0, 0, math.degrees(a)))

    def clipboard(root):
        B("CbBoard", (0.9, 0.06, 1.2), (0, 0, 0), M("cb_board", "#a8754a", 0.7), root, bevel=0.03)
        B("CbPaper", (0.78, 0.02, 1.0), (0, 0.04, 0.05), M("nb_page", "#fff8e8", 0.8), root, bevel=0.0)
        B("CbClip", (0.36, 0.1, 0.18), (0, 0.07, -0.5), M("cb_clip", "#d8d8dc", 0.3, 0.8), root, bevel=0.02)
        page_lines(root, "Cb", -0.36, 0.72, 0.055, -0.4, n=5, seed=31)

    def pancakes(root):
        C("PcPlate", 0.85, 0.08, (0, 0.04, 0), M("plate", "#ffffff", 0.4), root, segs=24)
        for k in range(5):
            C(f"Pc{k}", 0.62 - (k % 2) * 0.03, 0.17, (0, 0.18 + k * 0.17, 0), M("pancake", "#e8a85a", 0.7), root, segs=24, bevel=0.06)
        C("PcSyrup", 0.6, 0.05, (0, 1.06, 0), M("syrup", "#b8641a", 0.15, emit="#7a3a08", es=0.4), root, segs=24, bevel=0.02)
        for k in range(4):
            a = 2 * math.pi * k / 4 + 0.4
            B(f"PcDrip{k}", (0.12, 0.35, 0.08), (math.sin(a) * 0.6, 0.92, math.cos(a) * 0.6), M("syrup", "#b8641a", 0.15, emit="#7a3a08", es=0.4), root, bevel=0.04)
        B("PcButter", (0.3, 0.18, 0.3), (0, 1.17, 0), M("butter", "#fff0a0", 0.5), root, bevel=0.04)

    def pizza(root):
        C("PzBoard", 1.5, 0.12, (0, 0.06, 0), M("pz_board", "#b07a48", 0.7), root, segs=32)
        C("PzCrust", 1.3, 0.14, (0, 0.19, 0), M("pz_crust", "#e0a85a", 0.7), root, segs=32, bevel=0.05)
        C("PzCheese", 1.12, 0.05, (0, 0.27, 0), M("pz_cheese", "#ffd36a", 0.55), root, segs=32, bevel=0.0)
        rnd = random.Random(4)
        for k in range(9):
            a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.2, 0.85)
            C(f"PzPep{k}", 0.17, 0.04, (math.cos(a) * r, 0.3, math.sin(a) * r), M("pz_pep", "#c8402a", 0.5), root, segs=12, bevel=0.0)
        for k in range(3):
            B(f"PzCut{k}", (2.3, 0.02, 0.03), (0, 0.305, 0), M("pz_cut", "#c98a3a", 0.7), root, bevel=0.0, rot=(0, 0, 60 * k))

    def fishbowl(root):
        """An empty fishbowl (no fish): water ball, glass rim, a few pebbles, a little plant. ~1.6 tall."""
        sphere("FbWater", 0.8, T(0, 0.82, 0), M("fb_water", "#9fdcff", 0.05, 0.0, emit="#6ac0f0", es=0.5), root, scale=(1, 1, 0.92), segs=20)
        torus("FbRim", 0.5, 0.06, T(0, 1.55, 0), M("fb_rim", "#e8f6ff", 0.1), root, segs=(28, 6))
        C("FbBase", 0.5, 0.1, (0, 0.05, 0), M("fb_rim", "#e8f6ff", 0.1), root, segs=20)
        for k in range(3):
            sphere(f"FbGlint{k}", 0.07, T(-0.38 + k * 0.08, 1.05 + k * 0.12, 0.62), M("glint", "#ffffff", 0.2, emit="#ffffff", es=2.0), root, segs=6)

    def sleeping_bag(root):
        """Theo's sleeping bag on the floor (he sits in it, back to the bed): the bag + a fold of lining + a pillow."""
        B("SbBag", (2.4, 0.6, 5.0), (0, 0.3, 1.6), M("sb_bag", "#3a5ad8", 0.8), root, bevel=0.28)
        B("SbFold", (2.45, 0.66, 1.0), (0, 0.34, -0.6), M("sb_lining", "#7ac8ff", 0.85), root, bevel=0.25)
        B("SbPillow", (2.0, 0.5, 1.2), (0, 0.6, -1.6), M("pillow", "#ffffff", 0.85), root, bevel=0.25)
        for k in range(4):
            B(f"SbStitch{k}", (2.42, 0.62, 0.06), (0, 0.31, 0.6 + k * 0.9), M("sb_stitch", "#2a44a8", 0.8), root, bevel=0.0)

    def party_hat(root):
        cols = ["#ff6a5a", "#ffd34d", "#3fb8a8", "#6a8ad8"]
        for k in range(4):
            bs.cone(f"PhBand{k}", 0.5 - k * 0.12, 0.38 - k * 0.12 if k < 3 else 0.02, 0.4, (0, 0.2 + k * 0.4, 0), M("ph_" + cols[k].lstrip("#"), cols[k], 0.6), root, segs=16)
        sphere("PhPom", 0.14, T(0, 1.68, 0), M("ph_pom", "#ffffff", 0.7), root, segs=8)

    items = {"clock_tower": clock_tower, "clock_glow": clock_glow, "clock_glow12": lambda r: clock_glow(r, (0.0, 0.0)), "treehouse": treehouse, "magic_circle": magic_circle, "wave_ring": wave_ring,
             "orb": orb, "knock_ring": knock_ring, "page_glow": page_glow,
             "notebook_green": notebook("#3fae5a"), "notebook_green_open": notebook("#3fae5a", "open"), "notebook_green_glow": notebook("#3fae5a", "glow"),
             "notebook_red": notebook("#e04a3a"), "notebook_red_open": notebook("#e04a3a", "open"), "notebook_red_glow": notebook("#e04a3a", "glow"),
             "pen": pen, "dog": dog, "swim_ring": swim_ring, "clipboard": clipboard, "pancakes": pancakes, "pizza": pizza, "fishbowl": fishbowl,
             "sleeping_bag": sleeping_bag, "party_hat": party_hat}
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
    sets = ("square", "woods")
    if want("props"):
        props()
    elif [k for k in only if k not in sets]:
        props([k for k in only if k not in sets])
    for k, fn in (("square", square), ("woods", woods)):
        if want(k):
            fn()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:24s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.2f} MB")
