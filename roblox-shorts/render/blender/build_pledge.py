"""Props for the "pledge" meme dub (shots/meme_pledge): a school-event dress for the honey square.

    python3 blender/build_pledge.py [-- names]   -> assets/meme/<name>.glb

flag_pole   green flag with a white hoist band, white crescent + star, on a pole with a weighted base (~9 studs)
bunting_gw  a 16-stud string of alternating green / white pennants (origin at the middle of the string)
plant_pot   terracotta pot with a round green bush
cricket_bat cricket bat, grip at the origin, blade along +Y in Three.js (hold it by the handle)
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


ITEMS = {"flag_pole": flag_pole, "bunting_gw": bunting_gw, "plant_pot": plant_pot, "cricket_bat": cricket_bat}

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
