"""Props for the "pledge" meme dub (shots/meme_pledge): a school-event dress for the honey square.

    python3 blender/build_pledge.py [-- names]   -> assets/meme/<name>.glb

flag_pole   green flag with a white hoist band, white crescent + star, on a pole with a weighted base (~9 studs)
bunting_gw  a 16-stud string of alternating green / white pennants (origin at the middle of the string)
plant_pot   terracotta pot with a round green bush
cricket_bat cricket bat, grip at the origin, blade along +Y in Three.js (hold it by the handle)
woven_wall  grape dub backdrop: a 34 x 17 stud basket-weave reed wall (tan / honey / brown slats over a dark backing,
            alternate slats pushed in and out), bottom centre at the origin, faces +Z; slats joined per material
leafy_plant grape dub: tall teal-green leafy plant (clumps of pointed leaves) in a terracotta pot (~6 studs)
green_mic   grape dub: handheld mic with a green foam head (same grip layout as cast/props/news_mic)
Built Z-up, front -Y (Three.js: Y up, front +Z). No text anywhere.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402,F401
import r6  # noqa: E402
from r6 import box, cyl, empty, mat, sculpt, sphere, star, tri  # noqa: E402

OUT = os.path.join(HERE, "..", "assets", "meme")
GREEN, WHITE = "#1f7a45", "#f6f6f2"


def M(name, col, rough=0.6, metal=0.0):
    return mat("pl_" + name, col, rough, metal)


def flag(root, w=3.6, h=2.4, x0=0.12, z0=7.6):
    """Flag plane in XZ (left edge at the pole), centre z = z0 - h/2."""
    g, wh = M("flaggreen", GREEN, 0.75), M("flagwhite", WHITE, 0.75)
    band = w * 0.25
    zc = z0 - h / 2
    box("FlagHoist", (band, 0.06, h), (x0 + band / 2, 0, zc), wh, root, bevel=0.0)
    box("FlagField", (w - band, 0.06, h), (x0 + band + (w - band) / 2, 0, zc), g, root, bevel=0.0)
    cx = x0 + band + (w - band) / 2
    cyl("FlagMoon", 0.62, 0.1, (cx - 0.08, 0, zc - 0.02), wh, root, axis="Y", segs=40, bevel=0.0)
    cyl("FlagMoonCut", 0.52, 0.13, (cx + 0.1, 0, zc + 0.1), g, root, axis="Y", segs=40, bevel=0.0)
    star("FlagStar", 0.22, 0.09, 0.16, (cx + 0.3, 0, zc + 0.28), wh, root, rot=(90, 0, -20), bevel=0.0)


def flag_pole(root):
    iron, base = M("pole", "#d9dbe0", 0.35, 0.7), M("polebase", "#3a3d46", 0.6)
    cyl("PoleBase", 0.7, 0.3, (0, 0, 0.15), base, root, segs=20, bevel=0.06)
    cyl("Pole", 0.08, 8.2, (0, 0, 4.1), iron, root, segs=10, bevel=0.0)
    sphere("PoleTop", 0.16, (0, 0, 8.25), M("poletop", "#e8b84a", 0.3, 0.8), root, segs=10)
    flag(root)


def bunting_gw(root, L=16.0, n=18, sag=0.7):
    s = M("string", "#f3efe6", 0.7)
    g, wh = M("flaggreen", GREEN, 0.75), M("flagwhite", WHITE, 0.75)
    pts = [(-L / 2 + L * i / 24, -sag * math.sin(math.pi * i / 24)) for i in range(25)]
    for i in range(24):
        (xa, za), (xb, zb) = pts[i], pts[i + 1]
        ln = math.hypot(xb - xa, zb - za)
        box(f"Str{i}", (ln + 0.02, 0.04, 0.04), ((xa + xb) / 2, 0, (za + zb) / 2), s, root, bevel=0.0,
            rot=(0, -math.degrees(math.atan2(zb - za, xb - xa)), 0))
    for i in range(n):
        u = (i + 0.5) / n
        x = -L / 2 + L * u
        z = -sag * math.sin(math.pi * u)
        tri(f"Pen{i}", 0.75, 0.95, 0.04, (x, 0, z), g if i % 2 == 0 else wh, root)


def plant_pot(root):
    cyl("Pot", 0.75, 1.1, (0, 0, 0.55), M("terracotta", "#c8643a", 0.8), root, segs=16, bevel=0.06, radius2=0.95)
    cyl("PotRim", 1.0, 0.22, (0, 0, 1.12), M("terracotta2", "#b5562f", 0.8), root, segs=16, bevel=0.05)
    sculpt("Bush", [("ball", (1.9, 1.9, 1.5), (0, 0, 1.9), None), ("ball", (1.2, 1.2, 1.2), (0.45, -0.2, 2.5), None),
                    ("ball", (1.1, 1.1, 1.0), (-0.5, 0.3, 2.45), None)], M("bush", "#4f9e3e", 0.9), root, voxel=0.06, smooth=6, decimate=0.5)


def cricket_bat(root):
    grip, wood = M("batgrip", "#1b1c22", 0.8), M("willow", "#e6c98f", 0.6)
    cyl("BatGrip", 0.11, 1.0, (0, 0, 0.1), grip, root, segs=10, bevel=0.02)
    for i in range(4):
        cyl(f"BatRing{i}", 0.125, 0.05, (0, 0, -0.25 + i * 0.25), M("batring", "#2f8a4c", 0.7), root, segs=10, bevel=0.0)
    cyl("BatNeck", 0.1, 0.3, (0, 0, 0.72), wood, root, segs=10, bevel=0.02, radius2=0.18)
    box("BatBlade", (0.42, 0.15, 1.6), (0, 0, 1.65), wood, root, bevel=0.06)
    box("BatSpine", (0.2, 0.11, 1.3), (0, 0.1, 1.65), wood, root, bevel=0.05)
    box("BatToe", (0.44, 0.16, 0.08), (0, 0, 2.45), M("willow2", "#c9a86a", 0.6), root, bevel=0.02)


def join_by_material(root):
    """Join every mesh under root that shares a material into one object (hundreds of slats -> a few draw calls)."""
    groups = {}
    for ob in root.children_recursive:
        if ob.type == "MESH" and ob.data.materials:
            groups.setdefault(ob.data.materials[0].name, []).append(ob)
    for name, obs in groups.items():
        if len(obs) < 2:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for ob in obs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
        obs[0].name = "Woven_" + name


def woven_wall(root, W=34.0, H=17.0):
    """Basket weave: a checkerboard of 1.2-stud blocks, each three reeds wide, horizontal and vertical in turn, over a
    dark backing (the gaps read as the weave's shadow lines)."""
    import random
    rnd = random.Random(5)
    back = M("weaveback", "#4a2c14", 0.95)
    box("WeaveBack", (W + 0.6, 0.3, H + 0.6), (0, 0.3, H / 2), back, root, bevel=0.0)
    cols = [M("reed_a", "#d09550", 0.85), M("reed_b", "#b07438", 0.85), M("reed_c", "#e0b06c", 0.85), M("reed_d", "#94592a", 0.85)]
    B, n = 1.2, 3
    s = B / n
    nx, nz = int(W / B), int(H / B)
    for j in range(nz):
        for i in range(nx):
            cx, cz = -W / 2 + (i + 0.5) * B, (j + 0.5) * B
            horiz = (i + j) % 2 == 0
            for k in range(n):
                c = cols[(k + (0 if horiz else 2) + rnd.randrange(2)) % 4]
                off = (k - (n - 1) / 2) * s
                if horiz:
                    sz, ctr = (B - 0.06, 0.12, s - 0.06), (cx, -0.05, cz + off)
                else:
                    sz, ctr = (s - 0.06, 0.12, B - 0.06), (cx + off, -0.05, cz)
                box(f"R{j}_{i}_{k}", sz, ctr, c, root, bevel=0.025)
    join_by_material(root)


def leafy_plant(root):
    cyl("Pot", 0.7, 1.0, (0, 0, 0.5), M("terracotta", "#c8643a", 0.8), root, segs=16, bevel=0.06, radius2=0.9)
    cyl("PotRim", 0.95, 0.2, (0, 0, 1.02), M("terracotta2", "#b5562f", 0.8), root, segs=16, bevel=0.05)
    leaf = [M("leaf_a", "#2f8a7a", 0.85), M("leaf_b", "#3fa38f", 0.85), M("leaf_c", "#24705f", 0.85)]
    import random
    rnd = random.Random(3)
    for i in range(15):
        az = i * 137.5
        h = 1.6 + (i % 5) * 0.9 + rnd.uniform(0, 0.4)
        r = 0.25 + 0.12 * (i % 4)
        x, y = r * math.cos(math.radians(az)), r * math.sin(math.radians(az))
        sculpt(f"Leaf{i}", [("ball", (0.9, 0.5, 1.9), (x * 2.2, y * 2.2, h + 0.6), (rnd.uniform(-25, 25), rnd.uniform(-25, 25), az))],
               leaf[i % 3], root, voxel=0.05, smooth=4, decimate=0.5)


def green_mic(root):
    box("MicHandle", (0.2, 0.2, 0.95), (0, -0.5, 0.2), M("michandle", "#1b1c22", 0.5), root, bevel=0.06)
    box("MicBand", (0.3, 0.3, 0.1), (0, -0.5, 0.62), M("micband", "#2a2b31", 0.4, 0.4), root, bevel=0.03)
    box("MicHead", (0.5, 0.44, 0.56), (0, -0.5, 0.92), M("micfoam", "#2e9e52", 0.95), root, bevel=0.14)


ITEMS = {"flag_pole": flag_pole, "bunting_gw": bunting_gw, "plant_pot": plant_pot, "cricket_bat": cricket_bat,
         "woven_wall": woven_wall, "leafy_plant": leafy_plant, "green_mic": green_mic}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for nm, fn in ITEMS.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = empty(nm)
        fn(root)
        r6.export(os.path.join(OUT, f"{nm}.glb"))
        print(nm, os.path.getsize(os.path.join(OUT, f"{nm}.glb")) // 1024, "KB")
