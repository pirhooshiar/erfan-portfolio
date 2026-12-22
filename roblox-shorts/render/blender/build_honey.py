"""Sets + story props for "Kai Drank the Honey Cup" (Roblox style, original, no text, no logos).

    blender -b --factory-startup -P blender/build_honey.py                    # everything
    blender -b --factory-startup -P blender/build_honey.py -- square props    # only some
    (or bpyenv/bin/python blender/build_honey.py -- ...)

Built by REUSE (owner, Dec 22): the town square is the Gold Door square (build_ggd.square layout: plaza, bunting, lamps,
trees, the three building rows) re-dressed: the stage + doors are swapped for the Honey Cup pavilion and table, the
back-middle buildings for the school (flat roof Kai sings on), plus a fog-bell tower, the Mayor's goat garden, a
fountain, cafe tables, benches, window flower boxes, blank shop signs and a far rooftop row. The cafeteria is the
Part 1 diner (build_p1v4.diner) re-dressed. The porch is the Small Box porch (build_sbx.porch) with grass for snow.
Blokko's bedroom is the Gold Door room (assets/ggd/room.glb, used as is). New: the Fog Woods (woods edge meadow, the
path, the root hole) - built with the Small Box forest kit (pine, mound) in night colours.

Sets (assets/honey/<set>.glb): square, cafeteria, woods, porch.
Props (assets/honey/<prop>.glb): honey_cup, plain_cup, megaphone, stew_bowl, goat, goat_calm, goose, shoes, lantern,
lantern_off, owl, eyes, bell, honey_glow.

Same conventions as build_ggd.py: positions in THREE.JS coordinates through T(x, y, z); every set is built round the
origin with its own floor (shots: "ground": false). Props face +z, origin on the ground under their middle
(hand props: origin at the grip).

Square: plaza y 0. Cup table centre (0, 0, -12), 7 x 2.2, top y 2.4 (cups go at y 2.4); pavilion canopy behind it
(posts only on the back half), honeycomb screen at z -17. School: x -16..16, front wall z -38, flat roof top y 16
(parapet 1.0 high on the front edge z -38.4); Kai stands at (0, 16, -39.6). Bell tower at (-24, -24), the bell
(prop) hangs from (-24, 16.6, -24). Goat garden: fence x 17..31, z 15..29 (gate gap at x 22..25 on z 15), goat house
at (28, 0, 26). Fountain (-22, 0, 14) r 3.2. Cafe tables x -34..-24, z 22..32. Crowd area x -14..14, z -6..16.
Cafeteria: floor y 0, back wall z -14. Serving counter x -15..-3 at z -9.6 (top y 3.2), lunch lady stands at z -11.5.
Long tables (top y 2.6, benches top y 1.5) at z -3.5 and x 6..16 / 9.5; open floor x -10..4, z -2..10.
Woods: meadow (grass) z > 4, fence z 7 (gap |x| < 3), the town far off in +z; woods floor z < 4; path x -2.5..2.5 to
z -90; the root hole x -6..6, z -50..-38, floor y -5; owl branch on the tree at (5.6, -22) (perch (3.8, 7.2, -22));
eyes bushes round (-5, -28).
Porch: = sbx porch (deck top y 0.6, x -7..7, z -5..3; door x -1.5..1.5 in the wall z -5), grass yard.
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
import build_p1v4 as bp  # noqa: E402  (town kit: building, tree, lamp, window_grid, diner)
import build_ggd as gg  # noqa: E402  (the Gold Door square this square is re-dressed from)
import build_sbx as bs  # noqa: E402  (pine, mound, cone, strand, porch)

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "honey")
T, B, C = bp.T, bp.B, bp.C


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("hc_" + name, col, rough, metal, emit, es)


HONEY = lambda: M("honey", "#ffb020", 0.2, 0.1, emit="#ff9a10", es=2.4)  # noqa: E731
GOLD = lambda: M("gold", "#e9b23c", 0.3, 0.9)  # noqa: E731
GOLDGLOW = lambda: M("goldglow", "#ffe29a", 0.3, 0.2, emit="#ffc44a", es=2.6)  # noqa: E731
WATER = lambda: M("water", "#bfe8ff", 0.05, 0.0, emit="#9fd8ff", es=0.5)  # noqa: E731
GLASS = lambda: M("glass_cup", "#e8f6ff", 0.08, 0.0)  # noqa: E731
FLOWERS = ["#ff6b8a", "#ffd34d", "#ffffff", "#ff9a3a", "#b48aff", "#6ad0ff"]


def flower_box(root, nm, x, y, z, w=2.4, axis="z", seed=0):
    """Window/planter box with a row of flowers (axis z: box runs along x)."""
    rnd = random.Random(seed)
    if axis == "z":
        B(nm, (w, 0.6, 0.8), (x, y, z), M("planterbox", "#8a5a3a", 0.8), root, bevel=0.0)
        for i in range(int(w / 0.5)):
            c = FLOWERS[rnd.randrange(len(FLOWERS))]
            sphere(f"{nm}F{i}", 0.26, T(x - w / 2 + 0.3 + i * 0.5, y + 0.5, z + rnd.uniform(-0.15, 0.15)), M("fl_" + c.lstrip("#"), c, 0.6), root, segs=6)
    else:
        B(nm, (0.8, 0.6, w), (x, y, z), M("planterbox", "#8a5a3a", 0.8), root, bevel=0.0)
        for i in range(int(w / 0.5)):
            c = FLOWERS[rnd.randrange(len(FLOWERS))]
            sphere(f"{nm}F{i}", 0.26, T(x + rnd.uniform(-0.15, 0.15), y + 0.5, z - w / 2 + 0.3 + i * 0.5), M("fl_" + c.lstrip("#"), c, 0.6), root, segs=6)


def bench(root, nm, x, z, yaw=0):
    """Park bench (seat top y 1.4), 4 long; yaw 0 = seat faces +z."""
    g = empty(nm)
    wood, iron = M("benchwood", "#b8743e", 0.7), M("iron", "#2f3640", 0.5, 0.5)
    B(nm + "Seat", (4.0, 0.25, 1.2), (0, 1.3, 0), wood, g, bevel=0.05)
    B(nm + "Back", (4.0, 1.0, 0.2), (0, 2.1, -0.6), wood, g, bevel=0.05)
    for sx in (-1, 1):
        B(nm + f"Leg{sx}", (0.2, 1.2, 1.1), (sx * 1.7, 0.6, 0), iron, g, bevel=0.0)
    g.location = T(x, 0, z)
    g.rotation_euler = (0, 0, math.radians(yaw))
    g.parent = root


def umbrella_table(root, nm, x, z, col):
    C(nm + "Top", 1.3, 0.15, (x, 2.5, z), M("cafetop", "#f4efe6", 0.5), root, segs=16)
    C(nm + "Leg", 0.12, 2.5, (x, 1.25, z), M("iron", "#2f3640", 0.5, 0.5), root, segs=8)
    C(nm + "Pole", 0.08, 4.4, (x, 4.6, z), M("iron", "#2f3640", 0.5, 0.5), root, segs=6)
    bs.cone(nm + "Canopy", 2.6, 0.2, 1.2, (x, 7.0, z), M("canopy_" + col.lstrip("#"), col, 0.7), root, segs=8)
    for k in range(2):
        a = k * math.pi + 0.4
        B(nm + f"Chair{k}", (0.9, 1.4, 0.9), (x + math.sin(a) * 2.0, 0.7, z + math.cos(a) * 2.0), M("chair_c", "#3f8fd8", 0.5), root, bevel=0.1)


def blank_sign(root, nm, x, y, z, icon, axis="x", face=1):
    """Hanging blade sign off a wall: a board with a simple ICON shape (cup, loaf, star), never letters."""
    iron = M("iron", "#2f3640", 0.5, 0.5)
    board = M("signboard", "#f4e2b8", 0.6)
    if axis == "x":   # wall faces +x*face; the blade sticks out along x
        B(nm + "Arm", (1.8, 0.12, 0.12), (x + face * 0.9, y + 1.0, z), iron, root, bevel=0.0)
        B(nm, (1.6, 1.3, 0.15), (x + face * 1.0, y, z), board, root, bevel=0.05)
        for s in (-1, 1):
            p = (x + face * 1.0, y, z + s * 0.1)
            if icon == "cup":
                C(nm + f"Cup{s}", 0.35, 0.6, p, HONEY(), root, segs=10, r2=0.25)
            elif icon == "loaf":
                sphere(nm + f"Loaf{s}", 0.42, T(*p), M("loaf", "#d08a3a", 0.7), root, scale=(1.3, 0.6, 0.7), segs=8)
            else:
                star(nm + f"Star{s}", 0.45, 0.2, 0.06, T(*p), M("signstar", "#e05a5a", 0.6), root, rot=(90, 0, 0))
    else:
        B(nm + "Arm", (0.12, 0.12, 1.8), (x, y + 1.0, z + face * 0.9), iron, root, bevel=0.0)
        B(nm, (0.15, 1.3, 1.6), (x, y, z + face * 1.0), board, root, bevel=0.05)
        sphere(nm + "Icon", 0.4, T(x, y, z + face * 1.0), M("signstar", "#e05a5a", 0.6), root, scale=(0.5, 1, 1), segs=8)


# ------------------------------------------------------------------ the town square (the Gold Door square, re-dressed)
def square(name="square"):
    r6.reset()
    root = empty("honey_square")
    pav, pav2 = M("paving_h", "#ead8b4", 0.85), M("paving_h2", "#d2b88c", 0.85)
    B("Plaza", (96, 0.2, 96), (0, -0.1, 0), pav, root, bevel=0.0)
    for i in range(-5, 6):
        B(f"PaveBandX{i}", (96, 0.02, 0.45), (0, 0.005, i * 8.0 + 2), pav2, root, bevel=0.0)
        B(f"PaveBandZ{i}", (0.45, 0.02, 96), (i * 8.0, 0.007, 0), pav2, root, bevel=0.0)
    B("Far", (500, 0.2, 500), (0, -0.25, 0), bp.M("asphalt", "#4a4d57", 0.9), root, bevel=0.0)
    # ---- the Honey Cup: a honeycomb-tiled circle, the cup table, a canopy on the back half, a honeycomb screen
    C("CupCircle", 9.0, 0.04, (0, 0.02, -12), M("hexstone", "#f0c870", 0.7), root, segs=6, bevel=0.0)
    C("CupCircleIn", 7.6, 0.05, (0, 0.025, -12), M("hexstone2", "#f6dca0", 0.7), root, segs=6, bevel=0.0)
    wood = M("tablewood", "#8a5a32", 0.7)
    B("CupTable", (7.0, 0.3, 2.2), (0, 2.25, -12), wood, root, bevel=0.06)
    for sx in (-1, 1):
        B(f"CupTableLeg{sx}", (0.35, 2.1, 1.8), (sx * 3.1, 1.05, -12), wood, root, bevel=0.05)
    B("CupCloth", (7.2, 0.06, 2.4), (0, 2.42, -12), M("cloth_gold", "#ffcf4a", 0.8), root, bevel=0.0)
    B("CupClothFront", (7.2, 1.3, 0.06), (0, 1.8, -10.82), M("cloth_gold", "#ffcf4a", 0.8), root, bevel=0.0)
    for i in range(7):  # little honeycomb hexes on the cloth front
        c = C(f"ClothHex{i}", 0.32, 0.04, (-2.7 + i * 0.9, 1.8, -10.78), M("hexgold", "#e08a10", 0.5), root, segs=6, bevel=0.0)
        c.rotation_euler = (math.radians(90), 0, 0)
    # honey pot (left) and water jug (right) on the table
    C("HoneyPot", 0.75, 1.3, (-2.5, 3.05, -12.4), M("honeypot", "#ffd070", 0.15, 0.0, emit="#ffb030", es=1.6), root, segs=16)
    C("HoneyPotLid", 0.85, 0.25, (-2.5, 3.8, -12.4), GOLD(), root, segs=16)
    sphere("HoneyPotKnob", 0.2, T(-2.5, 4.05, -12.4), GOLD(), root, segs=8)
    C("WaterJug", 0.6, 1.4, (2.5, 3.1, -12.4), M("jug", "#d8f0ff", 0.08, 0.0, emit="#a8dcff", es=0.4), root, segs=16, r2=0.45)
    C("WaterJugTop", 0.48, 0.2, (2.5, 3.9, -12.4), M("jugrim", "#6aa8e0", 0.4), root, segs=16)
    # canopy: 5 posts on the back half, a ring beam and a honey-gold dome; glowing finial
    for k in range(5):
        a = math.radians(-90 - k * 45)
        px, pz = math.cos(a) * 7.2, -12 + math.sin(a) * 7.2
        if pz > -12.5:
            px, pz = (-7.2 if px < 0 else 7.2), -12.6
        C(f"CanopyPost{k}", 0.35, 9.0, (px, 4.5, pz), M("post_w", "#fff6e6", 0.6), root, segs=12)
    torus("CanopyRing", 7.2, 0.35, T(0, 9.0, -12), M("post_w", "#fff6e6", 0.6), root, rot=(0, 0, 0), segs=(40, 6))
    sphere("CanopyDome", 7.6, T(0, 9.0, -12), M("dome_honey", "#f3a92a", 0.5), root, scale=(1, 1, 0.42), segs=24)
    sphere("CanopyFinial", 0.6, T(0, 12.6, -12), GOLDGLOW(), root, segs=10)
    for k in range(16):  # scalloped trim round the dome edge
        a = 2 * math.pi * k / 16
        sphere(f"CanopyScallop{k}", 0.55, T(math.cos(a) * 7.4, 8.7, -12 + math.sin(a) * 7.4), M("dome_trim", "#fff0c0", 0.6), root, segs=8)
    # honeycomb screen behind the Cup Keeper (warm backdrop for close-ups)
    B("CombScreen", (12, 7.5, 0.4), (0, 3.75, -17.4), M("combback", "#c97a18", 0.7), root, bevel=0.05)
    rnd = random.Random(3)
    for i in range(9):
        for j in range(5):
            x = -5.2 + i * 1.3 + (0.65 if j % 2 else 0)
            if x > 5.4:
                continue
            col = "#ffc23a" if rnd.random() < 0.7 else "#ffe08a"
            c = C(f"Comb{i}_{j}", 0.62, 0.15, (x, 1.0 + j * 1.15 + 0.2, -17.15), M("comb_" + col.lstrip("#"), col, 0.4, emit=col, es=0.35), root, segs=6, bevel=0.0)
            c.rotation_euler = (math.radians(90), 0, math.radians(30))
    for sx in (-1, 1):  # big flower pots either side of the table
        C(f"CupPot{sx}", 1.0, 1.4, (sx * 5.2, 0.7, -10.6), M("terracotta", "#c8643a", 0.8), root, segs=12)
        for k in range(6):
            c = FLOWERS[k % 6]
            sphere(f"CupPotFl{sx}{k}", 0.45, T(sx * 5.2 + math.cos(k) * 0.5, 1.75 + (k % 2) * 0.35, -10.6 + math.sin(k) * 0.5), M("fl_" + c.lstrip("#"), c, 0.6), root, segs=8)
    # ---- bunting, lamps, trees (as the Gold Door square), more lamps round the edge
    lamp_pts = ((-14, -2), (14, -2), (-16, 12), (16, 12), (-12, -26), (12, -26), (-34, 0), (34, 0), (-34, 24), (34, 24))
    for k, (lx, lz) in enumerate(lamp_pts):
        bp.lamp(root, f"Lamp{k}", lx, lz)
    cols = ["#ffb020", "#ffffff", "#3fb8a8", "#e05a5a", "#ffd34d", "#6a8ad8"]
    for k, ((x0, z0), (x1, z1)) in enumerate((((-16, 12), (16, 12)), ((-14, -2), (-16, 12)), ((14, -2), (16, 12)))):
        n = 20 if k == 0 else 9
        for i in range(n):
            u = (i + 0.5) / n
            x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * u
            y = 10.8 - math.sin(u * math.pi) * 0.6
            r6.tri(f"Flag{k}_{i}", 0.8, 1.0, 0.04, T(x, y, z), M("flag_" + cols[i % 6].lstrip("#"), cols[i % 6], 0.7), root,
                   rot=(0, 0, math.degrees(math.atan2(-(z1 - z0), x1 - x0))))
    for k, (tx, tz) in enumerate(((-24, -14), (24, -14), (-30, 6), (30, 6), (-28, 34), (10, 34))):
        B(f"Planter{k}", (3.4, 1.0, 3.4), (tx, 0.5, tz), bp.M("planter", "#b5a892", 0.7), root, bevel=0.15)
        bp.tree(root, f"Tree{k}", tx, tz, h=8 + (k % 3), r=2.5, col=["#5fae4a", "#4f9e3e", "#6dbb52"][k % 3])
    # ---- the school (back middle): brick, big windows, steps, a flat roof with a parapet, water tank, vents
    brick, cream = M("brick", "#c45a42", 0.85), M("cream", "#fff2dc", 0.6)
    B("School", (32, 16, 12), (0, 8, -44), brick, root, bevel=0.1)
    B("SchoolBand", (32.4, 0.6, 0.6), (0, 6.0, -37.9), cream, root, bevel=0.05)
    B("SchoolBase", (32.4, 0.8, 0.5), (0, 0.4, -37.9), cream, root, bevel=0.05)
    bp.window_grid(root, "SchW", -15, -4, 7.0, 15.0, -38.0, 3, 2, "#fff2dc", lit_frac=0.6, seed=7)
    bp.window_grid(root, "SchW2", 4, 15, 7.0, 15.0, -38.0, 3, 2, "#fff2dc", lit_frac=0.6, seed=8)
    bp.window_grid(root, "SchW3", -15, 15, 1.4, 5.2, -38.0, 6, 1, "#fff2dc", lit_frac=0.5, seed=9)
    B("SchDoorWay", (5.0, 5.4, 0.4), (0, 2.7, -37.9), cream, root, bevel=0.05)
    B("SchDoorL", (2.2, 4.8, 0.3), (-1.15, 2.4, -37.75), M("door_blue", "#2f5fa8", 0.6), root, bevel=0.04)
    B("SchDoorR", (2.2, 4.8, 0.3), (1.15, 2.4, -37.75), M("door_blue", "#2f5fa8", 0.6), root, bevel=0.04)
    for i in range(3):
        B(f"SchStep{i}", (8 - i, 0.3, 1.0), (0, 0.15 + i * 0.3, -36.8 + i * 0.5 - 0.0), cream, root, bevel=0.03)
    C("SchClock", 1.6, 0.3, (0, 12.6, -37.85), cream, root, segs=24).rotation_euler = (math.radians(90), 0, 0)
    for k in range(12):  # clock ticks only (no numbers)
        a = 2 * math.pi * k / 12
        B(f"SchTick{k}", (0.12, 0.35, 0.05), (math.sin(a) * 1.25, 12.6 + math.cos(a) * 1.25, -37.65), M("ink", "#1b1c22", 0.6), root, bevel=0.0,
          rot=(0, -math.degrees(a), 0))
    B("SchHandH", (0.14, 0.8, 0.05), (0, 12.95, -37.62), M("ink", "#1b1c22", 0.6), root, bevel=0.0)
    B("SchHandM", (0.9, 0.1, 0.05), (0.45, 12.6, -37.6), M("ink", "#1b1c22", 0.6), root, bevel=0.0)
    roof = M("roof_flat", "#8d8f96", 0.9)
    B("SchRoof", (32.4, 0.3, 12.4), (0, 15.85, -44), roof, root, bevel=0.0)
    B("SchParapetF", (32.4, 1.0, 0.5), (0, 16.5, -38.15), cream, root, bevel=0.04)
    B("SchParapetB", (32.4, 1.0, 0.5), (0, 16.5, -49.85), cream, root, bevel=0.04)
    for sx in (-1, 1):
        B(f"SchParapetS{sx}", (0.5, 1.0, 12.0), (sx * 15.95, 16.5, -44), cream, root, bevel=0.04)
    C("WaterTank", 2.2, 3.6, (11, 19.6, -46), M("tank", "#8fb4c8", 0.5, 0.3), root, segs=16)
    bs.cone("WaterTankTop", 2.4, 0.2, 1.2, (11, 22.0, -46), M("tankroof", "#5a7a8a", 0.6), root, segs=16)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"TankLeg{sx}{sz}", (0.25, 2.0, 0.25), (11 + sx * 1.5, 16.9, -46 + sz * 1.5), M("iron", "#2f3640", 0.5, 0.5), root, bevel=0.0)
    for k, x in enumerate((-11, -7, 5)):
        B(f"Vent{k}", (1.6, 1.4, 1.6), (x, 16.7, -46.5), M("vent", "#b8bcc4", 0.5, 0.4), root, bevel=0.1)
        C(f"VentCap{k}", 0.6, 0.6, (x, 17.7, -46.5), M("vent", "#b8bcc4", 0.5, 0.4), root, segs=10)
    C("SchFlagPole", 0.15, 7.0, (-13.5, 19.5, -48), M("iron", "#2f3640", 0.5, 0.5), root, segs=8)
    B("SchFlag", (2.6, 1.6, 0.06), (-12.1, 22.0, -48), M("flag_honey", "#ffb020", 0.7), root, bevel=0.0)
    sphere("SchFlagStar", 0.45, T(-12.1, 22.0, -47.95), M("flag_white", "#ffffff", 0.7), root, scale=(1, 0.2, 1), segs=8)
    for i in range(10):  # pennants along the roof's front edge
        r6.tri(f"RoofFlag{i}", 0.7, 0.9, 0.04, T(-13.5 + i * 3.0, 17.6, -38.0), M("flag_" + cols[i % 6].lstrip("#"), cols[i % 6], 0.7), root)
    # ---- buildings: back row (either side of the school), two side rows, a front row (as the Gold Door square)
    pal = [("#e8a86a", "#fff2dc"), ("#7fb6e0", "#f2f6fa"), ("#86d0c8", "#f0fbfa"), ("#9fd08a", "#f4faee"), ("#c9a3e0", "#f8f0fc"),
           ("#f2d36b", "#fffaf0"), ("#f0a070", "#fff6ea"), ("#a8c8e8", "#f4f8ff")]
    awn = [("#e08a10", "#ffffff"), ("#3fb8a8", "#ffffff"), ("#e05a5a", "#ffffff"), ("#6a8ad8", "#ffffff")]
    _B = bp.B
    bp.B = lambda *a_, **k_: _B(*a_, **dict(k_, bevel=0.0))  # far buildings: no bevels (keeps the glb small)
    for i, (x0, x1) in enumerate(((-46, -31), (-31, -16.4), (16.4, 31), (31, 46))):
        c, t = pal[i % len(pal)]
        bp.building(root, f"BkBld{i}", x0 + 0.2, x1 - 0.2, -38, 10, 15 + (i * 5) % 9, c, t, seed=i, face=1, awning=awn[i % 4])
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
    # far rooftop row behind the school (what Kai's roof shots look at) and behind the front row
    rnd = random.Random(11)
    for i in range(12):
        x0 = -66 + i * 11
        h = rnd.uniform(12, 24)
        c, t = pal[(i * 5) % len(pal)]
        _B(f"FarBld{i}", (10.4, h, 10), (x0 + 5.5, h / 2, -66 - (i % 3) * 6), M("far_" + c.lstrip("#"), c, 0.85), root, bevel=0.0)
        for j in range(max(1, int(h / 5))):  # one lit strip per floor (cheap: the far row is only ever soft background)
            if rnd.random() < 0.7:
                _B(f"WinLitFar{i}_{j}", (7.6, 1.4, 0.1), (x0 + 5.5, 3.5 + j * 5, -60.9 - (i % 3) * 6), M("farlit", "#ffe0a0", 0.5, emit="#ffc56a", es=1.4), root, bevel=0.0)
        _B(f"FarBldF{i}", (10.4, h, 10), (x0 + 5.5, h / 2, 66 + (i % 3) * 6), M("far_" + c.lstrip("#"), c, 0.85), root, bevel=0.0)
    bp.B = _B
    # ---- flower boxes under the shop windows, blank shop signs (icons only), benches
    for i, (x0, x1) in enumerate(((-46, -28), (-28, -10), (10, 28), (28, 46))):
        cx = (x0 + x1) / 2
        flower_box(root, f"FrBox{i}", cx + (x1 - x0) * 0.15, 0.6, 40.6, w=(x1 - x0) * 0.4, seed=i)
    for sx in (-1, 1):
        for i, zc in enumerate((-24, -4, 18)):
            flower_box(root, f"SdBox{sx}{i}", sx * 40.6, 0.6, zc + 3, w=6.0, axis="x", seed=10 + i)
            blank_sign(root, f"SdSign{sx}{i}", sx * 41.9, 6.8, zc - 5, ["cup", "loaf", "star"][(i + (sx > 0)) % 3], axis="x", face=-sx)
    for k, (x, z, yaw) in enumerate(((-20, 2, 90), (20, 2, -90), (-8, 28, 180), (8, 28, 180), (-30, -20, 90))):
        bench(root, f"Bench{k}", x, z, yaw)
    # ---- the fog bell tower (stone, open belfry; the bell itself is a prop)
    st, st2 = M("stone", "#8a8f99", 0.9), M("stone_d", "#6f747e", 0.9)
    bx, bz = -24.0, -24.0
    B("BellTower", (4.4, 13.0, 4.4), (bx, 6.5, bz), st, root, bevel=0.1)
    for k in range(4):
        B(f"BellBand{k}", (4.7, 0.4, 4.7), (bx, 3.0 + k * 3.2, bz), st2, root, bevel=0.05)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"BellPillar{sx}{sz}", (0.8, 4.6, 0.8), (bx + sx * 1.8, 15.3, bz + sz * 1.8), st, root, bevel=0.08)
    B("BellRoof", (5.4, 0.6, 5.4), (bx, 17.9, bz), st2, root, bevel=0.1)
    bs.cone("BellSpire", 3.4, 0.15, 4.0, (bx, 20.2, bz), M("roof_teal", "#3f8a8a", 0.7), root, segs=4)
    B("BellBeam", (4.0, 0.35, 0.35), (bx, 16.9, bz), M("beam", "#6b4630", 0.7), root, bevel=0.03)
    C("BellLamp", 0.5, 0.6, (bx, 11.0, bz + 2.4), M("bulb", "#fff1c9", 0.3, emit="#ffd98a", es=3.0), root, segs=10)
    # ---- the Mayor's goat garden: grass, picket fence (gate gap), a red goat house, a flower bed, hay
    B("GoatGrass", (14, 0.1, 14), (24, 0.05, 22), M("grass", "#6fbf55", 0.95), root, bevel=0.0)
    pk = M("picket", "#ffffff", 0.6)
    for i in range(18):
        x = 17.2 + i * 0.8
        if 22.0 < x < 25.0:
            continue
        B(f"GPicketF{i}", (0.3, 2.0, 0.15), (x, 1.0, 15.0), pk, root, bevel=0.0)
        B(f"GPicketB{i}", (0.3, 2.0, 0.15), (x, 1.0, 29.0), pk, root, bevel=0.0)
    for i in range(18):
        z = 15.2 + i * 0.8
        B(f"GPicketL{i}", (0.15, 2.0, 0.3), (17.0, 1.0, z), pk, root, bevel=0.0)
        B(f"GPicketR{i}", (0.15, 2.0, 0.3), (31.0, 1.0, z), pk, root, bevel=0.0)
    for sx, (a, b) in enumerate(((17.0, 22.0), (25.0, 31.0))):
        B(f"GRailF{sx}", (b - a, 0.2, 0.1), ((a + b) / 2, 1.4, 14.95), pk, root, bevel=0.0)
    B("GoatHouse", (4.0, 3.2, 3.4), (28, 1.6, 26.2), M("barnred", "#c0392b", 0.7), root, bevel=0.08)
    for sx in (-1, 1):
        B(f"GoatRoof{sx}", (2.6, 0.3, 4.0), (28 + sx * 1.0, 3.75, 26.2), M("roof_white", "#f4efe6", 0.7), root, bevel=0.05, rot=(0, sx * 32, 0))
    B("GoatDoor", (1.4, 2.0, 0.1), (28, 1.0, 24.45), M("barndark", "#5a1c14", 0.8), root, bevel=0.0)
    B("Hay", (1.8, 1.0, 1.2), (24.5, 0.5, 27.4), M("hay", "#e8c45a", 0.9), root, bevel=0.15)
    flower_box(root, "GoatBed", 20.0, 0.3, 28.2, w=4.0, seed=31)
    C("MayorPole", 0.15, 9.0, (30.0, 4.5, 30.5), M("iron", "#2f3640", 0.5, 0.5), root, segs=8)
    B("MayorFlag", (2.8, 1.7, 0.06), (31.5, 8.0, 30.5), M("flag_teal", "#3fb8a8", 0.7), root, bevel=0.0)
    star("MayorFlagStar", 0.5, 0.22, 0.08, T(31.5, 8.0, 30.45), M("flag_white", "#ffffff", 0.7), root, rot=(90, 0, 0))
    # ---- fountain (left), cafe tables (front left)
    fx, fz = -22.0, 14.0
    C("FountainRim", 3.2, 1.0, (fx, 0.5, fz), M("stone_l", "#d8d2c6", 0.7), root, segs=24)
    C("FountainWater", 2.9, 0.1, (fx, 0.95, fz), WATER(), root, segs=24, bevel=0.0)
    C("FountainCol", 0.5, 2.6, (fx, 2.3, fz), M("stone_l", "#d8d2c6", 0.7), root, segs=12)
    C("FountainBowl", 1.4, 0.4, (fx, 3.6, fz), M("stone_l", "#d8d2c6", 0.7), root, segs=16, r2=0.8)
    sphere("FountainSpray", 0.8, T(fx, 4.4, fz), WATER(), root, scale=(1, 1, 0.7), segs=10)
    for k, (x, z) in enumerate(((-33, 23), (-27, 27), (-33, 31), (-27, 35))):
        umbrella_table(root, f"Cafe{k}", x, z, ["#e08a10", "#3fb8a8", "#e05a5a", "#6a8ad8"][k])
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ the school cafeteria (the Part 1 diner, re-dressed)
def cafeteria(name="cafeteria"):
    """bp.diner() rebuilt with school colours: the booths/counter/stools/jukebox are swapped for long tables, benches
    and a serving counter with stew pots; same room box (34 x 30, back wall z -14)."""
    r6.reset()
    root = empty("honey_cafeteria")
    B("Floor", (36, 0.3, 32), (0, -0.15, -2), M("cafefloor", "#f4f1ea", 0.5), root, bevel=0.0)
    for i in range(-9, 9):
        for j in range(-9, 7):
            if (i + j) % 2 == 0:
                B(f"Chk{i}_{j}", (2.0, 0.03, 2.0), (i * 2.0 + 1, 0.01, j * 2.0 + 1), M("cafechk", "#3fb8a8", 0.5), root, bevel=0.0)
    wall = M("cafewall", "#fff0c8", 0.8)
    B("Back", (36, 14, 0.6), (0, 7, -14.3), wall, root, bevel=0.0)
    B("BackStripe", (36, 0.8, 0.2), (0, 4.0, -13.95), M("cafestripe", "#e08a10", 0.5), root, bevel=0.0)
    B("Wainscot", (36, 3.0, 0.2), (0, 1.5, -14.0), M("cafewain", "#3f8a8a", 0.6), root, bevel=0.0)
    for sx in (-1, 1):
        B(f"Side{sx}", (0.6, 14, 32), (sx * 18.3, 7, -2), wall, root, bevel=0.0)
        B(f"SideWain{sx}", (0.2, 3.0, 32), (sx * 18.0, 1.5, -2), M("cafewain", "#3f8a8a", 0.6), root, bevel=0.0)
    for k in range(3):  # bright windows on the back wall (sky, a tree, the school yard)
        x = 4 + k * 5.0
        B(f"Win{k}", (4.0, 4.6, 0.3), (x, 8.2, -14.0), M("cafewin", "#cfe8ff", 0.2, emit="#dff0ff", es=0.9), root, bevel=0.0)
        B(f"WinF{k}", (4.5, 5.1, 0.2), (x, 8.2, -14.08), M("trim_w", "#f4efe6", 0.6), root, bevel=0.05)
        B(f"WinTree{k}", (1.6, 1.8, 0.1), (x + 0.8, 7.2, -13.83), M("wintree", "#7cc860", 0.8, emit="#7cc860", es=0.3), root, bevel=0.0)
    for sx in (-1, 1):  # side windows
        for k in range(3):
            z = -9 + k * 7.0
            B(f"SWin{sx}{k}", (0.3, 4.4, 4.0), (sx * 17.95, 8.0, z), M("cafewin", "#cfe8ff", 0.2, emit="#dff0ff", es=0.9), root, bevel=0.0)
            B(f"SWinF{sx}{k}", (0.2, 4.9, 4.5), (sx * 18.0, 8.0, z), M("trim_w", "#f4efe6", 0.6), root, bevel=0.05)
    # serving counter (back left) with three stew pots, trays, the sneeze glass
    B("Counter", (12, 3.0, 2.2), (-9, 1.5, -9.6), M("counterfront", "#8fb4c8", 0.4, 0.4), root, bevel=0.06)
    B("CounterTop", (12.4, 0.25, 2.6), (-9, 3.1, -9.7), M("steel", "#d8dce2", 0.25, 0.8), root, bevel=0.04)
    B("SneezeGlass", (12, 0.1, 1.4), (-9, 5.0, -9.4), M("sneeze", "#e8f6ff", 0.05), root, bevel=0.0)
    for sx in (-1, 1):
        C(f"SneezePost{sx}", 0.08, 1.9, (-9 + sx * 5.8, 4.1, -8.9), M("steel", "#d8dce2", 0.25, 0.8), root, segs=6)
    stew = M("stew", "#6fd040", 0.4, emit="#4ab020", es=0.5)
    for k in range(3):
        x = -13 + k * 4.0
        C(f"Pot{k}", 1.1, 1.0, (x, 3.7, -10.0), M("potsteel", "#a8b0bc", 0.3, 0.8), root, segs=16)
        C(f"PotStew{k}", 1.0, 0.08, (x, 4.2, -10.0), stew if k != 1 else M("soup_orange", "#ffa040", 0.5), root, segs=16, bevel=0.0)
        for b in range(3):
            sphere(f"PotBubble{k}{b}", 0.14, T(x - 0.4 + b * 0.4, 4.27, -10.0 + (b % 2) * 0.3), stew if k != 1 else M("soup_orange", "#ffa040", 0.5), root, segs=6)
    for i in range(5):
        B(f"Tray{i}", (1.6, 0.1, 1.2), (-2.4, 3.3 + i * 0.12, -9.2), M("tray_" + ["e05a5a", "3f8fd8", "5fbf6a", "ffd34d", "e05a5a"][i],
          "#" + ["e05a5a", "3f8fd8", "5fbf6a", "ffd34d", "e05a5a"][i], 0.4), root, bevel=0.02)
    # long tables + benches (right side and back), the open floor stays clear for the cast
    tbl, bn = M("tabletop_w", "#f4f1ea", 0.4), M("bench_blue", "#3f6fd8", 0.5)
    legs = M("steel", "#d8dce2", 0.25, 0.8)
    for k, (x0, x1, z) in enumerate(((6, 16, -3.5), (6, 16, 3.5), (6, 16, 10.0), (-16, -6, 5.5))):
        cx, L = (x0 + x1) / 2, x1 - x0
        B(f"Table{k}", (L, 0.3, 2.4), (cx, 2.6, z), tbl, root, bevel=0.05)
        for sx in (-1, 1):
            B(f"TableLeg{k}{sx}", (0.25, 2.45, 2.0), (cx + sx * (L / 2 - 0.6), 1.22, z), legs, root, bevel=0.0)
            B(f"Bench{k}{sx}", (L, 0.25, 1.0), (cx, 1.5, z + sx * 1.9), bn, root, bevel=0.04)
            B(f"BenchLeg{k}{sx}", (L - 1.0, 1.35, 0.2), (cx, 0.68, z + sx * 1.9), legs, root, bevel=0.0)
        for i in range(int(L / 2.5)):  # lunch trays + cartons on the tables (plain colours, no labels)
            tx = x0 + 1.4 + i * 2.5
            B(f"TTray{k}_{i}", (1.4, 0.08, 1.0), (tx, 2.79, z + (0.5 if i % 2 else -0.5)), M("tray_ffd34d", "#ffd34d", 0.4), root, bevel=0.0)
            B(f"TCart{k}_{i}", (0.35, 0.6, 0.35), (tx + 0.3, 3.1, z + (0.5 if i % 2 else -0.5)), M("carton", "#f4f6fa", 0.6), root, bevel=0.03)
    # pennant garlands, ceiling lamps, a clock with ticks only, shape posters (no text), plants, bins
    cols = ["#e08a10", "#3fb8a8", "#ffffff", "#e05a5a", "#6a8ad8"]
    for k, (x0, x1, z) in enumerate(((-17.5, 17.5, -13.5), (-17.5, 17.5, 0.0))):
        n = 26
        for i in range(n):
            u = (i + 0.5) / n
            r6.tri(f"CFlag{k}_{i}", 0.8, 1.0, 0.04, T(x0 + (x1 - x0) * u, 12.0 - math.sin(u * math.pi) * 0.9, z), M("flag_" + cols[i % 5].lstrip("#"), cols[i % 5], 0.7), root)
    for k in range(6):
        x = -12.5 + k * 5.0
        C(f"PendCord{k}", 0.05, 3.0, (x, 12.6, -2.0), M("iron", "#2f3640", 0.5, 0.5), root, segs=6, bevel=0.0)
        C(f"PendShade{k}", 1.1, 0.9, (x, 10.6, -2.0), M("shade_teal", "#3f8a8a", 0.5), root, segs=16, r2=0.3)
        sphere(f"PendBulb{k}", 0.35, T(x, 10.1, -2.0), M("bulb", "#fff1c9", 0.3, emit="#ffd98a", es=3.0), root, segs=10)
    C("Clock", 1.3, 0.25, (-9, 10.0, -13.85), M("clockface", "#ffffff", 0.5), root, segs=24).rotation_euler = (math.radians(90), 0, 0)
    for k in range(12):
        a = 2 * math.pi * k / 12
        B(f"Tick{k}", (0.1, 0.3, 0.05), (-9 + math.sin(a) * 1.0, 10.0 + math.cos(a) * 1.0, -13.7), M("ink", "#1b1c22", 0.6), root, bevel=0.0, rot=(0, -math.degrees(a), 0))
    B("ClockHand", (0.12, 0.7, 0.05), (-9, 10.3, -13.66), M("ink", "#1b1c22", 0.6), root, bevel=0.0)
    for k, (x, col, shape) in enumerate(((-15.5, "#6a8ad8", "apple"), (15.0, "#e05a5a", "star"), (-3.0, "#5fbf6a", "carrot"))):
        B(f"Poster{k}", (2.6, 3.2, 0.1), (x, 7.5, -13.95), M("poster_" + col.lstrip("#"), col, 0.7), root, bevel=0.0)
        if shape == "apple":
            sphere(f"PosterApple{k}", 0.8, T(x, 7.6, -13.85), M("apple", "#e8302a", 0.5), root, scale=(1, 0.2, 1), segs=10)
        elif shape == "star":
            star(f"PosterStar{k}", 0.9, 0.4, 0.06, T(x, 7.6, -13.85), M("signstar", "#ffd34d", 0.6), root, rot=(90, 0, 0))
        else:
            r6.tri(f"PosterCarrot{k}", 0.7, 1.8, 0.06, T(x, 8.5, -13.85), M("carrot", "#ff8a2a", 0.6), root)
    for k, x in enumerate((-17.0, 17.0)):
        C(f"PlantPot{k}", 0.8, 1.2, (x, 0.6, 8.0), M("terracotta", "#c8643a", 0.8), root, segs=12)
        sphere(f"Plant{k}", 1.3, T(x, 2.4, 8.0), M("leaf_g", "#4f9e3e", 0.85), root, segs=10)
    for k, col in enumerate(("#3f8fd8", "#5fbf6a")):
        C(f"Bin{k}", 0.7, 2.0, (-17.0, 1.0, -6.0 + k * 1.8), M("bin_" + col.lstrip("#"), col, 0.5), root, segs=12)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ the Fog Woods (night colours; the Small Box forest kit)
HOLE = (0.0, -44.0)
HX, HZ = 6.0, 6.0      # hole half-size (wide enough for a camera inside it)


def oak(root, nm, x, z, h, r, col, trunk="#4a3a3a"):
    B(nm + "Trunk", (0.9, h * 0.6, 0.9), (x, h * 0.3, z), M("trunk_" + trunk.lstrip("#"), trunk, 0.9), root, bevel=0.0)
    lv = M("leaf_" + col.lstrip("#"), col, 0.85)
    sphere(nm + "L0", r, T(x, h * 0.7, z), lv, root, segs=10)
    sphere(nm + "L1", r * 0.7, T(x + r * 0.5, h * 0.82, z - r * 0.2), lv, root, segs=8)
    sphere(nm + "L2", r * 0.65, T(x - r * 0.45, h * 0.86, z + r * 0.3), lv, root, segs=8)


def woods(name="woods"):
    r6.reset()
    root = empty("honey_woods")
    grass, moss, moss2 = M("grass_n", "#4f8a52", 0.95), M("moss", "#33463e", 0.95), M("moss2", "#2a3c36", 0.95)
    path = M("dirt", "#6b5a48", 0.95)
    # meadow (the town side, z > 4) and the town far off
    B("Meadow", (240, 0.2, 140), (0, -0.1, 74), grass, root, bevel=0.0)
    hx, hz = HOLE
    # woods floor round the hole (four slabs leave the hole open)
    B("WoodsN", (240, 0.2, 200), (0, -0.1, hz - HZ - 100), moss, root, bevel=0.0)          # z < hz - 3
    B("WoodsS", (240, 0.2, 4.0 - (hz + HZ)), (0, -0.1, (4.0 + hz + HZ) / 2), moss, root, bevel=0.0)
    B("WoodsW", (120 - HX, 0.2, 2 * HZ), (hx - HX - (120 - HX) / 2, -0.1, hz), moss, root, bevel=0.0)
    B("WoodsE", (120 - HX, 0.2, 2 * HZ), (hx + HX + (120 - HX) / 2, -0.1, hz), moss, root, bevel=0.0)
    B("PathA", (5.0, 0.03, 4.0 - (hz + HZ) + 0.0), (0, 0.015, (4.0 + hz + HZ) / 2), path, root, bevel=0.0)
    B("PathB", (5.0, 0.03, 44), (0, 0.015, hz - HZ - 22), path, root, bevel=0.0)
    # the root hole: mud walls, mud floor at y -5, roots across the walls, a few stones; a dark lip of torn roots
    mud, mud2 = M("mud", "#5a3e2a", 0.95), M("mud_wet", "#4a3020", 0.4)
    B("HoleFloor", (2 * HX, 0.3, 2 * HZ), (hx, -5.15, hz), mud2, root, bevel=0.0)
    for nm, sz, p in (("HoleWallN", (2 * HX + 0.6, 5.2, 0.3), (hx, -2.5, hz - HZ - 0.1)), ("HoleWallS", (2 * HX + 0.6, 5.2, 0.3), (hx, -2.5, hz + HZ + 0.1)),
                      ("HoleWallW", (0.3, 5.2, 2 * HZ), (hx - HX - 0.1, -2.5, hz)), ("HoleWallE", (0.3, 5.2, 2 * HZ), (hx + HX + 0.1, -2.5, hz))):
        B(nm, sz, p, mud, root, bevel=0.0)
    rnd = random.Random(5)
    root_m = M("root", "#7a5a3e", 0.85)
    for i in range(14):
        side = i % 4
        y = rnd.uniform(-4.2, -0.6)
        L = rnd.uniform(2.0, 4.0)
        if side < 2:
            z = hz + (HZ - 0.3) * (1 if side else -1)
            B(f"Root{i}", (L, 0.28, 0.28), (hx + rnd.uniform(-1.8, 1.8), y, z), root_m, root, bevel=0.1, rot=(0, rnd.uniform(-35, 35), 0))
        else:
            x = hx + (HX - 0.3) * (1 if side == 3 else -1)
            B(f"Root{i}", (0.28, 0.28, L), (x, y, hz + rnd.uniform(-1.8, 1.8)), root_m, root, bevel=0.1, rot=(rnd.uniform(-35, 35), 0, 0))
    for i in range(4):
        B(f"HoleStone{i}", (0.9, 0.6, 0.8), (hx + rnd.uniform(-2.2, 2.2), -4.75, hz + rnd.uniform(-2.2, 2.2)), M("stone_d", "#6f747e", 0.9), root, bevel=0.2)
    for i in range(10):  # torn turf round the lip
        a = 2 * math.pi * i / 10
        bs.mound(root, f"Lip{i}", hx + math.cos(a) * (HX + 0.6), hz + math.sin(a) * (HZ + 0.6), 0.9, y=0.0, flat=0.45, m=moss2)
    # the fence at the woods edge (gap on the path), lantern posts, the town far off in +z
    pk = M("fence_w", "#d8c8a8", 0.7)
    for i in range(40):
        x = -32 + i * 1.6
        if abs(x) < 3.0:
            continue
        B(f"Fence{i}", (0.3, 2.2, 0.3), (x, 1.1, 7.0), pk, root, bevel=0.03)
    for sx in (-1, 1):
        B(f"FenceRail{sx}", (29, 0.25, 0.15), (sx * 17.5, 1.6, 7.0), pk, root, bevel=0.0)
        B(f"FenceRail2{sx}", (29, 0.25, 0.15), (sx * 17.5, 0.8, 7.0), pk, root, bevel=0.0)
    for k, x in enumerate((-12, -4.5, 4.5, 12, 20, -20)):
        C(f"LPost{k}", 0.15, 4.6, (x, 2.3, 8.2), M("iron", "#2f3640", 0.5, 0.5), root, segs=8)
        B(f"LBox{k}", (0.8, 1.0, 0.8), (x, 4.9, 8.2), M("lantern_glow", "#ffe0a0", 0.3, emit="#ffb040", es=3.0), root, bevel=0.1)
        bs.cone(f"LCap{k}", 0.7, 0.1, 0.6, (x, 5.7, 8.2), M("iron", "#2f3640", 0.5, 0.5), root, segs=4)
    tl, tl2 = M("townlight", "#ffd38a", 0.4, emit="#ffc060", es=4.0), M("townlight2", "#ff9a6a", 0.4, emit="#ff7a4a", es=4.0)
    for i in range(14):   # houses across the meadow (lit windows), the bell tower and the school roof line
        x = -78 + i * 12 + rnd.uniform(-2, 2)
        h = rnd.uniform(7, 12)
        z = 70 + rnd.uniform(0, 14)
        B(f"TownHouse{i}", (9, h, 8), (x, h / 2, z), M("townhouse", "#3a3a5a", 0.9), root, bevel=0.0)
        B(f"TownRoof{i}", (10, 1.0, 9), (x, h + 0.4, z), M("townroof", "#2a2a44", 0.9), root, bevel=0.0)
        for j in range(2):
            B(f"TownWin{i}_{j}", (1.4, 1.6, 0.1), (x - 2 + j * 4, h * 0.55, z - 4.05), tl if (i + j) % 3 else tl2, root, bevel=0.0)
    B("TownTower", (4, 20, 4), (-28, 10, 92), M("townhouse", "#3a3a5a", 0.9), root, bevel=0.0)
    B("TownTowerLit", (1.4, 1.6, 0.1), (-28, 16, 89.95), tl, root, bevel=0.0)
    for i in range(22):  # meadow flowers + tufts
        x, z = rnd.uniform(-40, 40), rnd.uniform(10, 50)
        if abs(x) < 6 and z < 30:
            continue
        sphere(f"MTuft{i}", 0.6, T(x, 0.2, z), M("tuft", "#3f7a44", 0.9), root, scale=(1, 1, 0.5), segs=6)
    # trees: blue-green oaks and dark teal pines, never on the path, the hole or the owl/eyes clearings
    pcols = ["#2e5a5a", "#264d52", "#335f60"]
    ocols = ["#2f6a5a", "#3a5f7a", "#41566e", "#2c6a6a"]
    n = 0
    for i in range(240):
        x = rnd.choice((-1, 1)) * rnd.uniform(7.2, 46)     # crowns (r <= 3.6) stay out of the path's camera lane |x| < 3.5
        z = rnd.uniform(-110, 2.0)
        if abs(x - hx) < HX + 3 and abs(z - hz) < HZ + 3:
            continue
        if abs(x - 5.6) < 3.2 and abs(z + 22) < 3.2 or abs(x + 5.0) < 3.2 and abs(z + 28) < 3.2:
            continue
        if abs(x) < 7 and z > -8 and i % 2:   # thin out the edge so the treeline reads
            continue
        if i % 3 == 0:
            oak(root, f"Oak{n}", x, z, h=rnd.uniform(11, 16), r=rnd.uniform(2.6, 3.6), col=ocols[n % 4])
        else:
            bs.pine(root, f"Pine{n}", x, z, h=rnd.uniform(10, 17), r=rnd.uniform(2.4, 3.6), col=pcols[n % 3], snowy=False)
        n += 1
    # the owl's tree and branch
    B("OwlTrunk", (1.1, 14, 1.1), (5.6, 7.0, -22), M("trunk_4a3a3a", "#4a3a3a", 0.9), root, bevel=0.0)
    B("OwlBranch", (3.2, 0.4, 0.4), (4.2, 7.0, -22), M("trunk_4a3a3a", "#4a3a3a", 0.9), root, bevel=0.1)
    sphere("OwlLeaves", 3.2, T(6.2, 13.5, -22.5), M("leaf_3a5f7a", "#3a5f7a", 0.85), root, segs=10)
    # bushes along the path + the eyes clearing, glowing mushrooms (teal, pink, amber), fog banks (lilac)
    bush = M("bush", "#2a5a44", 0.85)
    for i in range(30):
        z = rnd.uniform(-90, 0)
        x = rnd.choice((-1, 1)) * rnd.uniform(3.2, 5.0)
        if abs(z - hz) < HZ + 2.5:
            continue
        sphere(f"Bush{i}", rnd.uniform(0.9, 1.5), T(x, 0.6, z), bush, root, scale=(1.2, 1, 0.8), segs=8)
    for k, (dx, dz, r) in enumerate(((-5.0, -28.0, 1.6), (-6.6, -27.0, 1.3), (-4.0, -29.6, 1.2), (-6.0, -30.0, 1.4))):
        sphere(f"EyeBush{k}", r, T(dx, r * 0.6, dz), bush, root, scale=(1.2, 1, 0.85), segs=10)
    mcols = [("#5affe0", "mush_teal"), ("#ff7ae0", "mush_pink"), ("#ffc84a", "mush_amber")]
    for i in range(46):
        z = rnd.uniform(-95, 2)
        x = rnd.choice((-1, 1)) * rnd.uniform(2.8, 9)
        if abs(z - hz) < HZ + 1.5 and abs(x) < HX + 1.5:
            continue
        col, nm = mcols[i % 3]
        C(f"MushStem{i}", 0.1, 0.4, (x, 0.2, z), M("mushstem", "#efe6d8", 0.7), root, segs=6, bevel=0.0)
        sphere(f"MushCap{i}", 0.26, T(x, 0.45, z), M(nm, col, 0.4, emit=col, es=2.2), root, scale=(1, 1, 0.55), segs=8)
    fog = M("fogbank", "#a48ee8", 0.95, emit="#8a6ee0", es=0.6)   # lilac glowing mist (kept off the path and camera lanes)
    for i in range(60):
        z = rnd.uniform(-110, 0)
        x = rnd.choice((-1, 1)) * rnd.uniform(12, 50)
        if abs(x - hx) < HX + 6 and abs(z - hz) < HZ + 6:
            continue
        sphere(f"Fog{i}", rnd.uniform(2.5, 4.2), T(x, 0.3, z), fog, root, scale=(1.5, 1.0, 0.3), segs=8)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ Blokko's porch (the Small Box porch, no snow)
def porch(name="porch"):
    """build_sbx.porch() with grass for the snow (yard, roof caps, shrub caps -> green) and the output here."""
    snow, out = bs.SNOW, bs.OUT
    bs.SNOW = lambda: M("grass_porch", "#6fbf55", 0.95)
    bs.OUT = OUT
    try:
        bs.porch(name)
    finally:
        bs.SNOW, bs.OUT = snow, out


# ------------------------------------------------------------------ props
def goat_body(root, happy=False):
    """The Mayor's goat, facing +z, origin on the ground; back ~2.6, horns ~4.2 studs. happy: eyes closed in two arcs."""
    fur, fur2 = M("goat_fur", "#f4f1ea", 0.85), M("goat_shade", "#d8d2c6", 0.85)
    hoof, horn = M("hoof", "#3a3230", 0.6), M("horn", "#b8a88a", 0.6)
    B("GBody", (1.5, 1.4, 2.8), (0, 2.0, 0), fur, root, bevel=0.4)
    for sx in (-1, 1):
        for sz in (-1, 1):
            B(f"GLeg{sx}{sz}", (0.4, 1.4, 0.4), (sx * 0.5, 0.7, sz * 1.0), fur2, root, bevel=0.1)
            B(f"GHoof{sx}{sz}", (0.42, 0.25, 0.42), (sx * 0.5, 0.12, sz * 1.0), hoof, root, bevel=0.05)
    B("GNeck", (0.8, 1.2, 0.8), (0, 2.8, 1.3), fur, root, bevel=0.25, rot=(-25, 0, 0))
    B("GHead", (1.0, 1.0, 1.3), (0, 3.5, 1.8), fur, root, bevel=0.3)
    B("GSnout", (0.8, 0.6, 0.6), (0, 3.25, 2.45), fur2, root, bevel=0.2)
    sphere("GNose", 0.12, T(0, 3.4, 2.76), M("goatnose", "#e8a0a0", 0.5), root, segs=6)
    B("GBeard", (0.3, 0.6, 0.25), (0, 2.75, 2.45), fur2, root, bevel=0.1)
    for sx in (-1, 1):
        B(f"GHorn{sx}", (0.22, 1.0, 0.22), (sx * 0.3, 4.3, 1.6), horn, root, bevel=0.08, rot=(-30, sx * 15, 0))
        B(f"GEar{sx}", (0.7, 0.2, 0.35), (sx * 0.7, 3.7, 1.6), fur2, root, bevel=0.08, rot=(0, sx * 20, 0))
        if happy:
            torus(f"GEye{sx}", 0.13, 0.04, T(sx * 0.3, 3.75, 2.46), M("ink", "#1b1c22", 0.6), root, rot=(90, 0, 0), segs=(10, 4))
        else:
            sphere(f"GEye{sx}", 0.12, T(sx * 0.3, 3.72, 2.46), M("ink", "#1b1c22", 0.6), root, segs=6)
            B(f"GBrow{sx}", (0.35, 0.09, 0.05), (sx * 0.3, 3.95, 2.47), M("ink", "#1b1c22", 0.6), root, bevel=0.0, rot=(0, sx * 18, 0))
    B("GTail", (0.25, 0.5, 0.25), (0, 2.6, -1.45), fur, root, bevel=0.08, rot=(30, 0, 0))
    torus("GCollar", 0.45, 0.07, T(0, 2.75, 1.25), M("collar_teal", "#3fb8a8", 0.5), root, rot=(65, 0, 0), segs=(14, 4))
    sphere("GBell", 0.14, T(0, 2.4, 1.55), GOLD(), root, segs=8)


def props(only=None):
    def honey_cup(root):
        """Gold cup (r 0.32, 0.8 tall) brimming with glowing honey, a drip down the side. Origin: under its base."""
        C("Cup", 0.32, 0.8, (0, 0.4, 0), GOLD(), root, segs=16, r2=0.26)
        C("CupFoot", 0.24, 0.12, (0, 0.06, 0), GOLD(), root, segs=12)
        C("Honey", 0.29, 0.06, (0, 0.82, 0), HONEY(), root, segs=16, bevel=0.0)
        sphere("HoneyDome", 0.27, T(0, 0.82, 0), HONEY(), root, scale=(1, 1, 0.3), segs=12)
        B("Drip", (0.1, 0.36, 0.06), (0.12, 0.66, 0.3), HONEY(), root, bevel=0.03)
        sphere("DripEnd", 0.07, T(0.12, 0.47, 0.31), HONEY(), root, segs=6)

    def plain_cup(root):
        C("Glass", 0.3, 0.8, (0, 0.4, 0), GLASS(), root, segs=16, r2=0.25)
        C("Water", 0.27, 0.5, (0, 0.3, 0), WATER(), root, segs=16, r2=0.23, bevel=0.0)

    def honey_glow(root):
        """A soft halo shell for the cup's close-ups (put it over honey_cup)."""
        sphere("Glow", 0.75, T(0, 0.85, 0), M("halo", "#ffd060", 0.5, emit="#ffb030", es=0.8), root, scale=(1, 1, 0.25), segs=12)

    def megaphone(root):
        """Orange megaphone, plain (no marks), mouthpiece at the origin, bell towards +z."""
        bs.cone("MegCone", 0.18, 0.75, 1.5, (0, 0, 0), M("meg_white", "#f4f4f2", 0.5), root, segs=16).rotation_euler = (math.radians(-90), 0, 0)
        torus("MegRim", 0.75, 0.09, T(0, 0, -0.76), M("meg_teal", "#2fa8c8", 0.5), root, rot=(90, 0, 0), segs=(20, 4))
        B("MegGrip", (0.18, 0.6, 0.25), (0, -0.4, 0.2), M("meg_white", "#ffffff", 0.5), root, bevel=0.05)

    def stew_bowl(root):
        C("Bowl", 0.55, 0.45, (0, 0.22, 0), M("bowl", "#f4f6fa", 0.4), root, segs=16, r2=0.35)
        C("Stew", 0.5, 0.05, (0, 0.44, 0), M("stew", "#6fd040", 0.4, emit="#4ab020", es=0.5), root, segs=16, bevel=0.0)
        for b in range(3):
            sphere(f"Lump{b}", 0.09, T(-0.2 + b * 0.2, 0.48, (b % 2) * 0.15), M("stew_lump", "#4a9a2a", 0.5), root, segs=6)
        B("Spoon", (0.1, 0.06, 0.7), (0.25, 0.6, 0.0), M("steel", "#d8dce2", 0.25, 0.8), root, bevel=0.02, rot=(30, 0, 0))

    def goat(root):
        goat_body(root)

    def goat_calm(root):
        goat_body(root, happy=True)

    def goose(root):
        """Grumpy white goose facing +z, origin on the ground; ~2.4 tall."""
        w, o = M("goose", "#f8f8f6", 0.7), M("beak", "#ff9a2a", 0.5)
        sphere("GooseBody", 0.8, T(0, 1.0, 0), w, root, scale=(0.8, 1.2, 0.75), segs=12)
        B("GooseNeck", (0.32, 1.1, 0.32), (0, 1.75, 0.65), w, root, bevel=0.12, rot=(-15, 0, 0))
        sphere("GooseHead", 0.3, T(0, 2.35, 0.8), w, root, segs=10)
        B("GooseBeak", (0.2, 0.14, 0.45), (0, 2.3, 1.15), o, root, bevel=0.05)
        for sx in (-1, 1):
            sphere(f"GooseEye{sx}", 0.06, T(sx * 0.17, 2.42, 0.97), M("ink", "#1b1c22", 0.6), root, segs=6)
            B(f"GooseBrow{sx}", (0.18, 0.05, 0.04), (sx * 0.15, 2.52, 1.0), M("ink", "#1b1c22", 0.6), root, bevel=0.0, rot=(0, -sx * 25, 0))
            B(f"GooseLeg{sx}", (0.1, 0.5, 0.1), (sx * 0.25, 0.25, 0.1), o, root, bevel=0.0)
            B(f"GooseFoot{sx}", (0.3, 0.06, 0.35), (sx * 0.25, 0.03, 0.25), o, root, bevel=0.0)
            sphere(f"GooseWing{sx}", 0.45, T(sx * 0.6, 1.1, -0.1), w, root, scale=(0.35, 1.0, 0.6), segs=8)

    def shoes(root):
        """Kai's sneakers (black, orange stripe), side by side, origin between them on the ground."""
        for sx in (-1, 1):
            B(f"Shoe{sx}", (0.55, 0.45, 1.1), (sx * 0.4, 0.28, 0), M("shoe_black", "#1f2026", 0.6), root, bevel=0.15, rot=(0, 0, sx * 12))
            B(f"Sole{sx}", (0.6, 0.12, 1.15), (sx * 0.4, 0.06, 0), M("sole_w", "#f4f4f2", 0.6), root, bevel=0.04, rot=(0, 0, sx * 12))
            B(f"Stripe{sx}", (0.57, 0.08, 0.7), (sx * 0.4, 0.32, -0.05), M("stripe_o", "#f08a1e", 0.6), root, bevel=0.0, rot=(0, 0, sx * 12))

    def lantern(root, lit=True):
        """Hand lantern, grip (top ring) at the origin, body hanging below."""
        iron = M("iron", "#2f3640", 0.5, 0.5)
        torus("LRing", 0.18, 0.04, T(0, 0, 0), iron, root, rot=(0, 90, 0), segs=(12, 4))
        bs.cone("LTop", 0.36, 0.08, 0.3, (0, -0.35, 0), iron, root, segs=6)
        glow = M("lantern_glow", "#ffe0a0", 0.3, emit="#ffb040", es=3.5) if lit else M("lantern_off", "#6a6070", 0.4)
        C("LBody", 0.28, 0.6, (0, -0.8, 0), glow, root, segs=6)
        for k in range(6):
            a = 2 * math.pi * k / 6
            B(f"LBar{k}", (0.05, 0.6, 0.05), (math.cos(a) * 0.3, -0.8, math.sin(a) * 0.3), iron, root, bevel=0.0)
        C("LBase", 0.34, 0.1, (0, -1.15, 0), iron, root, segs=6)

    def lantern_off(root):
        lantern(root, lit=False)

    def owl(root):
        """Round owl sitting (origin under its feet), big glowing amber eyes, facing +z. ~1.6 tall."""
        f, f2 = M("owl", "#8a6a4a", 0.85), M("owl_belly", "#d8c0a0", 0.85)
        sphere("OwlBody", 0.6, T(0, 0.65, 0), f, root, scale=(1, 0.9, 1.15), segs=12)
        sphere("OwlBelly", 0.45, T(0, 0.6, 0.25), f2, root, scale=(1, 0.6, 1.1), segs=10)
        sphere("OwlHead", 0.48, T(0, 1.35, 0.02), f, root, segs=12)
        for sx in (-1, 1):
            sphere(f"OwlEyeRing{sx}", 0.2, T(sx * 0.2, 1.4, 0.38), M("owl_face", "#efe2c8", 0.7), root, scale=(1, 0.4, 1), segs=10)
            sphere(f"OwlEye{sx}", 0.13, T(sx * 0.2, 1.4, 0.46), M("owl_eye", "#ffd040", 0.3, emit="#ffb020", es=3.0), root, segs=8)
            sphere(f"OwlPupil{sx}", 0.06, T(sx * 0.2, 1.4, 0.56), M("ink", "#1b1c22", 0.6), root, segs=6)
            r6.tri(f"OwlTuft{sx}", 0.25, 0.4, 0.08, T(sx * 0.3, 1.95, 0.0), f, root, rot=(0, 180, sx * 20))
            sphere(f"OwlWing{sx}", 0.35, T(sx * 0.55, 0.6, -0.05), f, root, scale=(0.35, 0.9, 1.4), segs=8)
        r6.tri("OwlBeak", 0.14, 0.18, 0.1, T(0, 1.3, 0.5), M("beak", "#ff9a2a", 0.5), root, rot=(-20, 0, 0))

    def eyes(root):
        """Three pairs of glowing eyes (the fireflies before they fly), facing +z, spread over a bush 3 wide."""
        g = M("eyes_glow", "#e8ff8a", 0.3, emit="#c8ff40", es=4.0)
        for k, (x, y) in enumerate(((-0.9, 1.4), (0.4, 1.9), (1.2, 1.0))):
            for sx in (-1, 1):
                sphere(f"Eye{k}{sx}", 0.12, T(x + sx * 0.2, y, 0), g, root, segs=8)

    def bell(root):
        """The fog bell: hangs from its origin (the top loop), bronze, mouth down at y -2.2."""
        br = M("bronze", "#c08a3a", 0.35, 0.8)
        torus("BLoop", 0.2, 0.06, T(0, -0.15, 0), br, root, rot=(0, 90, 0), segs=(12, 4))
        C("BBody", 0.9, 1.6, (0, -1.2, 0), br, root, segs=20, r2=0.5)
        C("BLip", 1.15, 0.3, (0, -2.05, 0), br, root, segs=20)
        sphere("BClapper", 0.25, T(0, -2.25, 0), M("iron", "#2f3640", 0.5, 0.5), root, segs=8)

    items = {"honey_cup": honey_cup, "plain_cup": plain_cup, "honey_glow": honey_glow, "megaphone": megaphone, "stew_bowl": stew_bowl,
             "goat": goat, "goat_calm": goat_calm, "goose": goose, "shoes": shoes, "lantern": lantern, "lantern_off": lantern_off,
             "owl": owl, "eyes": eyes, "bell": bell}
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
    for k, fn in (("square", square), ("cafeteria", cafeteria), ("woods", woods), ("porch", porch)):
        if want(k):
            fn()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:20s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.2f} MB")
