"""Props for "Let's Settle This" (shots/settle): bpyenv/bin/python blender/build_settle.py -> assets/bvg/<name>.glb
Our own designs (no game assets): golden egg, neon pedestal nest, laser alarm post, drop cage, big B / G buttons,
0 : 0 score panels, a microphone and the LOSER stage."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_bvg as B
from build_bvg import M, glow, text, join_by_material, box, cyl, sphere, mat, r6, BLUE, PINK


def egg(root):  # origin = middle of the egg, ~2.1 tall
    g = mat("bvg_goldegg", "#ffb81c", 0.22, 0.55, "#ff9d00", 0.55)
    sphere("EggLow", 0.86, (0, 0, -0.1), g, root, scale=(1, 1, 1.0), segs=40)
    sphere("EggTop", 0.855, (0, 0, -0.1), g, root, scale=(1, 1, 1.38), segs=40)
    sp = glow("eggspot", "#fff2b8", 1.6)
    for x, z, r in ((-0.42, 0.42, 0.13), (0.3, 0.1, 0.17), (-0.2, -0.38, 0.15), (0.46, 0.56, 0.09), (0.1, 0.8, 0.1)):
        y = -(max(0.05, 0.74 - x * x - ((z + 0.1) / (1.38 if z > -0.1 else 1)) ** 2)) ** 0.5
        sphere(f"Spot{x}", r, (x, y, z), sp, root, scale=(1, 0.25, 1), segs=16)


def pedestal(root):  # top at 2.4
    d, e = M("peddark", "#1a1830", 0.3, 0.3), glow("pedgold", "#ffc23a", 2.6)
    cyl("Base", 1.7, 0.4, (0, 0, 0.2), d, root, segs=36, bevel=0.06)
    cyl("Col", 1.15, 1.8, (0, 0, 1.2), d, root, segs=36, bevel=0.04)
    cyl("Top", 1.6, 0.35, (0, 0, 2.2), d, root, segs=36, bevel=0.06)
    for z in (0.42, 2.02, 2.4):
        cyl(f"Ring{z}", 1.62 if z != 0.42 else 1.72, 0.07, (0, 0, z), e, root, segs=36, bevel=0.0)


def cage(root):  # open bottom, 5.4 wide, 7.4 tall, origin on the floor
    m = M("cagebar", "#d5d9e6", 0.25, 0.85)
    r = glow("cagered", "#ff2a3a", 2.4)
    n, w, h = 6, 2.7, 7.4
    for k in range(n + 1):
        u = -w + 2 * w * k / n
        for x, y in ((u, -w), (u, w), (-w, u), (w, u)):
            cyl(f"Bar{k}{x:.1f}{y:.1f}", 0.09, h, (x, y, h / 2), m, root, segs=10, bevel=0.0)
    for z in (0.12, h):
        for s in (-1, 1):
            box(f"RX{z}{s}", (2 * w + 0.3, 0.26, 0.26), (0, s * w, z), r, root, bevel=0.0)
            box(f"RY{z}{s}", (0.26, 2 * w + 0.3, 0.26), (s * w, 0, z), r, root, bevel=0.0)
    box("Roof", (2 * w, 2 * w, 0.12), (0, 0, h), M("cageroof", "#2a2a33", 0.4, 0.5), root, bevel=0.0)
    join_by_material(root)


def siren(root):  # a red alarm light on a post
    cyl("Post", 0.14, 5.2, (0, 0, 2.6), M("sirenpost", "#2a2a33", 0.3, 0.6), root, segs=12, bevel=0.0)
    cyl("SBase", 0.62, 0.3, (0, 0, 5.3), M("sirenpost", "#2a2a33", 0.3, 0.6), root, segs=24, bevel=0.04)
    sphere("SDome", 0.56, (0, 0, 5.5), glow("siren", "#ff1f33", 5.0), root, scale=(1, 1, 1.15), segs=24)


def letter_desk(root, ch, col):  # one desk, one giant letter on the front
    front = M("deskfront", "#1a1830", 0.45)
    box("Top", (6.0, 3.0, 0.4), (0, 0, 3.6), M("desktop", "#f2f2f6", 0.35), root, bevel=0.12)
    box("Body", (5.8, 2.8, 3.4), (0, 0.05, 1.7), front, root, bevel=0.1)
    box("Edge", (6.0, 0.08, 0.1), (0, -1.52, 3.4), glow("neon_w", "#f4f0ff", 3.0), root, bevel=0.0)
    box("Plate", (3.2, 0.2, 2.8), (0, -1.45, 1.75), M("letplate" + ch, col, 0.3, 0.0, col, 0.35), root, bevel=0.2)
    text("Letter", ch, 2.7, (0, -1.6, 1.75), glow("txtwhite", "#ffffff", 1.6), root, depth=0.12)
    cyl("BtnBase", 1.5, 0.35, (0, 0, 3.95), M("btnbase", "#2a2a33", 0.3, 0.6), root, segs=36, bevel=0.06)
    join_by_material(root)


def score(root, word, col):  # panel 6.2 x 9, bottom at 0, with a giant 0
    box("Panel", (6.2, 0.5, 9.0), (0, 0.1, 4.5), M("bezel", "#15151c", 0.35, 0.3), root, bevel=0.2)
    e = glow("score" + word.lower(), col, 3.0)
    for s in (-1, 1):
        box(f"V{s}", (0.14, 0.1, 8.8), (s * 3.0, -0.2, 4.5), e, root, bevel=0.0)
    for z in (0.1, 6.9, 8.9):
        box(f"H{z}", (6.1, 0.1, 0.14), (0, -0.2, z), e, root, bevel=0.0)
    text("Word", word, 1.5, (0, -0.24, 7.9), glow("txtwhite", "#ffffff", 1.6), root, depth=0.12)
    text("Zero", "0", 6.6, (0, -0.24, 3.5), glow("zero" + word.lower(), col, 2.4), root, depth=0.16)
    join_by_material(root)


def mic(root):  # mic stand, head at 3.75
    m = M("micmetal", "#c9ccd8", 0.25, 0.85)
    cyl("Foot", 0.75, 0.14, (0, 0, 0.07), M("micdark", "#1d1d26", 0.4, 0.4), root, segs=28, bevel=0.03)
    cyl("Pole", 0.07, 3.3, (0, 0, 1.7), m, root, segs=12, bevel=0.0)
    cyl("Grip", 0.15, 0.6, (0, -0.1, 3.4), M("micdark", "#1d1d26", 0.4, 0.4), root, segs=16, bevel=0.0, rot=(20, 0, 0))
    sphere("Ball", 0.27, (0, 0.03, 3.8), m, root, segs=20)


def _feather():
    return M("chkwhite", "#f7f4ee", 0.85), M("chkred", "#e8202c", 0.5), M("chkbeak", "#ff8a1f", 0.45), M("chkeye", "#15151c", 0.2)


def chk_hood(root):  # origin = head centre, front = -Y: a chicken head worn as a hat, face stays open
    w, r, b, e = _feather()
    sphere("Dome", 1.08, (0, 0.02, 0.76), w, root, scale=(1.06, 1.24, 0.84), segs=36)
    for x in (-1, 1):
        sphere(f"Cheek{x}", 0.42, (x * 0.84, 0.2, -0.1), w, root, scale=(0.5, 1.3, 1.6), segs=20)
        sphere(f"White{x}", 0.24, (x * 0.42, -1.13, 1.1), M("chkeyew", "#ffffff", 0.2), root, scale=(1, 0.6, 1.1), segs=20)
        sphere(f"Pupil{x}", 0.12, (x * 0.38, -1.29, 1.09), e, root, scale=(1, 0.5, 1.1), segs=16)
    sphere("Back", 0.95, (0, 0.55, 0.05), w, root, scale=(0.95, 0.55, 1.1), segs=28)
    for k, (y, z, q) in enumerate(((-0.42, 1.62, 0.27), (0.0, 1.78, 0.34), (0.45, 1.66, 0.28))):
        sphere(f"Comb{k}", q, (0, y, z), r, root, scale=(0.5, 1, 1.25), segs=20)
    sphere("BeakT", 0.3, (0, -1.34, 0.86), b, root, scale=(0.95, 1.35, 0.42), segs=20)
    sphere("BeakB", 0.24, (0, -1.28, 0.72), b, root, scale=(0.9, 1.1, 0.35), segs=20)


def chk_body(root):  # origin = torso centre: round feather suit, bib and tail
    w, r, b, e = _feather()
    sphere("Belly", 1.22, (0, -0.12, -0.18), w, root, scale=(1.0, 0.98, 1.0), segs=36)
    box("Core", (2.3, 1.62, 2.3), (0, 0, 0), w, root, bevel=0.3)
    for k, a in enumerate((-32, 0, 32)):
        import math
        sphere(f"Tail{k}", 0.42, (0.55 * math.sin(math.radians(a)), 1.2, 0.35 + 0.3 * math.cos(math.radians(a))), w, root, scale=(0.5, 0.75, 1.5), segs=18)
    for k in range(9):
        x = -0.8 + 0.2 * k
        sphere(f"Ruff{k}", 0.24, (x, -0.8 - 0.2 * (1 - x * x), 0.86), w, root, scale=(1, 0.7, 1), segs=14)
    sphere("Wattle", 0.17, (0, -1.24, 0.72), r, root, scale=(0.8, 0.6, 1.4), segs=16)


def chk_wing(root):  # origin = arm centre
    w, r, b, e = _feather()
    sphere("Wing", 0.9, (0, 0, -0.45), w, root, scale=(0.9, 0.98, 1.6), segs=28)
    box("Sleeve", (1.3, 1.36, 2.3), (0, 0, -0.5), w, root, bevel=0.3)
    for k, x in enumerate((-0.4, 0, 0.4)):
        sphere(f"Tip{k}", 0.3, (x, 0, -1.72), w, root, scale=(0.85, 1.5, 1.2), segs=16)


def chk_leg(root):  # origin = leg centre: orange leg and a three-toed foot
    w, r, b, e = _feather()
    box("Thigh", (1.14, 1.34, 0.75), (0, 0, 0.1), w, root, bevel=0.28)
    box("Shin", (1.16, 1.3, 1.9), (0, 0, -0.62), b, root, bevel=0.16)
    for k, x in enumerate((-0.42, 0, 0.42)):
        sphere(f"Toe{k}", 0.3, (x, -0.5, -1.42), b, root, scale=(0.95, 2.6, 0.95), segs=18)


def loser(root):  # round stage + LOSER sign behind
    cyl("Stage", 4.2, 0.6, (0, 0, 0.3), M("peddark", "#1a1830", 0.3, 0.3), root, segs=48, bevel=0.05)
    cyl("StageRim", 4.24, 0.1, (0, 0, 0.42), glow("loserred", "#ff2a3a", 3.0), root, segs=48, bevel=0.0)
    box("SignB", (8.6, 0.4, 2.8), (0, 3.6, 8.6), M("signback", "#17142e", 0.5), root, bevel=0.15)
    for z in (7.25, 9.95):
        box(f"SE{z}", (8.6, 0.1, 0.12), (0, 3.36, z), glow("loserred", "#ff2a3a", 3.0), root, bevel=0.0)
    text("LoserT", "LOSER", 2.0, (0, 3.32, 8.6), glow("losertxt", "#ff3a48", 2.6), root, depth=0.16)
    for s in (-1, 1):
        cyl(f"Leg{s}", 0.14, 7.3, (s * 3.6, 3.7, 3.65), M("btnbase", "#2a2a33", 0.3, 0.6), root, segs=10, bevel=0.0)


ITEMS = {"gold_egg": egg, "pedestal": pedestal, "cage": cage, "siren": siren, "desk_b": lambda r: letter_desk(r, "B", "#2f7bff"),
         "desk_g": lambda r: letter_desk(r, "G", "#ff4fae"), "btn_pink": lambda r: B.btn_cap(r, "#ff4fae"),
         "score_b": lambda r: score(r, "BOYS", "#3f86ff"), "score_g": lambda r: score(r, "GIRLS", "#ff4fae"), "mic": mic, "loser_stage": loser,
         "chk_hood": chk_hood, "chk_body": chk_body, "chk_wing": chk_wing, "chk_leg": chk_leg}


if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for nm, fn in ITEMS.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = r6.empty(nm)
        fn(root)
        r6.export(os.path.join(B.OUT, f"{nm}.glb"))
        print(nm, os.path.getsize(os.path.join(B.OUT, f"{nm}.glb")) // 1024, "KB")
