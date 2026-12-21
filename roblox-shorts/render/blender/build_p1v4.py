"""Sets + story props for superhero Part 1 v4 "Channel Nine" (Roblox style, original, no text, no logos).

    bpyenv/bin/python blender/build_p1v4.py                 # everything (~20 s)
    bpyenv/bin/python blender/build_p1v4.py -- square lair  # only some (square lair room_kai room_theo house diner props)

Writes assets/p1v4/<set>.glb (sets: square, lair, room_kai, room_theo, house, diner) and assets/cast/props/<prop>.glb
(walkie, walkie_blue, feather_gray, feather_gold, hatch_lid, cage_door, news_mic). Every set is built round the origin
(the Three.js sun shadow covers +-24 studs there), has its own floor (shots set "ground": false) and no ceiling (walls
are tall enough that a level camera never sees past them).

Blender coordinates: Z up, a character faces -Y. Three.js (x, y, z) = Blender (x, -y, z) swapped: tx = bx, ty = bz,
tz = -by. Positions below are written in THREE.JS coordinates through T(x, y, z) so they match the shot JSONs.
Material names start with p4_; a few map to PBR textures in blender/eevee_shot.py (SET_SURF: p4_paving, p4_wood...).
Night-only window glow lives in objects named WinLit* (day shots drop them with "setStrip": "^WinLit").
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import bpy  # noqa: E402
import r6  # noqa: E402
from r6 import box, cyl, empty, mat, sphere, star, torus  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "assets", "p1v4")
PROPS_OUT = os.path.join(ROOT, "assets", "cast", "props")


def T(x, y, z):
    """Three.js position -> Blender location."""
    return (x, -z, y)


def B(name, size, pos, m, root, bevel=0.08, rot=None):
    """Box centred at a Three.js position; size is (x, y-height, z-depth) in Three.js axes."""
    sx, sy, sz = size
    return box(name, (sx, sz, sy), T(*pos), m, root, bevel=bevel, rot=rot)


def C(name, r, h, pos, m, root, segs=24, bevel=0.06, r2=None):
    """Upright cylinder; pos = Three.js centre."""
    return cyl(name, r, h, T(*pos), m, root, segs=segs, bevel=bevel, radius2=r2)


def M(name, col, rough=0.6, metal=0.0, emit=None, es=1.0):
    return mat("p4_" + name, col, rough, metal, emit, es)


GOLD = lambda: M("gold", "#f0bd45", 0.28, 1.0)  # noqa: E731
GOLD2 = lambda: M("gold_dark", "#c98f2a", 0.35, 1.0)  # noqa: E731


# ------------------------------------------------------------------ shared pieces
def window_grid(root, name, x0, x1, y0, y1, z, cols, rows, frame, lit_frac=0.35, seed=0, face=1, axis="z", glass="#8fb4d6"):
    """A grid of windows on a wall plane (axis z: wall at depth z facing +z*face; axis x: wall at x facing +x*face)."""
    rnd = random.Random(seed)
    g = M("glass", glass, 0.15, 0.2)
    lit = M("winlit", "#ffd58a", 0.5, emit="#ffc56a", es=1.6)
    fr = M("frame_" + frame.lstrip("#"), frame, 0.5)
    w = (x1 - x0) / cols
    h = (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows):
            cx, cy = x0 + w * (i + 0.5), y0 + h * (j + 0.5)
            ww, hh = w * 0.55, h * 0.55
            if axis == "z":
                B(f"{name}F{i}_{j}", (ww + 0.3, hh + 0.3, 0.2), (cx, cy, z + face * 0.08), fr, root, bevel=0.04)
                B(f"{name}G{i}_{j}", (ww, hh, 0.2), (cx, cy, z + face * 0.14), g, root, bevel=0.0)
                B(f"{name}S{i}_{j}", (ww + 0.5, 0.18, 0.4), (cx, cy - hh / 2 - 0.12, z + face * 0.25), fr, root, bevel=0.04)
                if rnd.random() < lit_frac:
                    B(f"WinLit{name}{i}_{j}", (ww * 0.98, hh * 0.98, 0.05), (cx, cy, z + face * 0.26), lit, root, bevel=0.0)
            else:
                B(f"{name}F{i}_{j}", (0.2, hh + 0.3, ww + 0.3), (z + face * 0.08, cy, cx), fr, root, bevel=0.04)
                B(f"{name}G{i}_{j}", (0.2, hh, ww), (z + face * 0.14, cy, cx), g, root, bevel=0.0)
                B(f"{name}S{i}_{j}", (0.4, 0.18, ww + 0.5), (z + face * 0.25, cy - hh / 2 - 0.12, cx), fr, root, bevel=0.04)
                if rnd.random() < lit_frac:
                    B(f"WinLit{name}{i}_{j}", (0.05, hh * 0.98, ww * 0.98), (z + face * 0.26, cy, cx), lit, root, bevel=0.0)


def building(root, name, x0, x1, z, depth, height, col, trim, seed, face=1, awning=None, door=True, axis="z"):
    """Town building: body, trim bands, cornice, windows over a shopfront (door, big window, striped awning)."""
    body = M("bld_" + col.lstrip("#"), col, 0.8)
    tr = M("trim_" + trim.lstrip("#"), trim, 0.6)
    w = x1 - x0
    cx = (x0 + x1) / 2
    if axis == "z":
        B(name, (w, height, depth), (cx, height / 2, z - face * depth / 2), body, root, bevel=0.1)
        B(name + "Cornice", (w + 0.6, 0.8, 0.9), (cx, height - 0.2, z + face * 0.1), tr, root, bevel=0.1)
        B(name + "Band", (w + 0.2, 0.5, 0.5), (cx, 5.4, z + face * 0.1), tr, root, bevel=0.06)
        B(name + "Base", (w + 0.2, 0.6, 0.4), (cx, 0.3, z + face * 0.1), tr, root, bevel=0.06)
        floors = max(1, int((height - 6.5) / 4.2))
        window_grid(root, name + "W", x0 + 0.6, x1 - 0.6, 6.2, 6.2 + floors * 4.2, z, max(2, int(w / 3.4)), floors, trim, seed=seed, face=face)
        if door:
            B(name + "Door", (2.2, 3.6, 0.3), (cx - w * 0.25, 1.8, z + face * 0.1), M("door", "#6b4630", 0.6), root, bevel=0.05)
            B(name + "Shop", (w * 0.45, 3.0, 0.3), (cx + w * 0.15, 2.3, z + face * 0.12), M("glass", "#8fb4d6", 0.15, 0.2), root, bevel=0.0)
            B(name + "ShopF", (w * 0.45 + 0.4, 3.4, 0.25), (cx + w * 0.15, 2.3, z + face * 0.06), tr, root, bevel=0.05)
            B(f"WinLit{name}Shop", (w * 0.43, 2.8, 0.05), (cx + w * 0.15, 2.3, z + face * 0.3), M("winlit", "#ffd58a", 0.5, emit="#ffc56a", es=1.6), root, bevel=0.0)
        if awning:
            n = max(3, int(w / 1.6))
            for i in range(n):
                c = awning[i % 2]
                B(f"{name}Awn{i}", (w / n, 0.3, 2.4), (x0 + (i + 0.5) * w / n, 4.6, z + face * 1.2), M("awn_" + c.lstrip("#"), c, 0.7), root,
                  bevel=0.04, rot=(math.degrees(face * 0.35), 0, 0))
    else:  # wall along z at x = z-arg, facing +x*face
        B(name, (depth, height, w), (z - face * depth / 2, height / 2, cx), body, root, bevel=0.1)
        B(name + "Cornice", (0.9, 0.8, w + 0.6), (z + face * 0.1, height - 0.2, cx), tr, root, bevel=0.1)
        B(name + "Band", (0.5, 0.5, w + 0.2), (z + face * 0.1, 5.4, cx), tr, root, bevel=0.06)
        floors = max(1, int((height - 6.5) / 4.2))
        window_grid(root, name + "W", x0 + 0.6, x1 - 0.6, 6.2, 6.2 + floors * 4.2, z, max(2, int(w / 3.4)), floors, trim, seed=seed, face=face, axis="x")
        if door:
            B(name + "Door", (0.3, 3.6, 2.2), (z + face * 0.1, 1.8, cx - w * 0.25), M("door", "#6b4630", 0.6), root, bevel=0.05)
            B(name + "Shop", (0.3, 3.0, w * 0.45), (z + face * 0.12, 2.3, cx + w * 0.15), M("glass", "#8fb4d6", 0.15, 0.2), root, bevel=0.0)
            B(f"WinLit{name}Shop", (0.05, 2.8, w * 0.43), (z + face * 0.3, 2.3, cx + w * 0.15), M("winlit", "#ffd58a", 0.5, emit="#ffc56a", es=1.6), root, bevel=0.0)
        if awning:
            n = max(3, int(w / 1.6))
            for i in range(n):
                c = awning[i % 2]
                B(f"{name}Awn{i}", (2.4, 0.3, w / n), (z + face * 1.2, 4.6, x0 + (i + 0.5) * w / n), M("awn_" + c.lstrip("#"), c, 0.7), root,
                  bevel=0.04, rot=(0, 0, math.degrees(-face * 0.35)))


def tree(root, name, x, z, h=7.0, r=2.6, col="#5fae4a"):
    B(name + "Trunk", (0.7, h * 0.55, 0.7), (x, h * 0.275, z), M("trunk", "#7a5234", 0.9), root, bevel=0.15)
    lv = M("leaf_" + col.lstrip("#"), col, 0.85)
    sphere(name + "Leaf0", r, T(x, h * 0.62, z), lv, root, segs=12)
    sphere(name + "Leaf1", r * 0.75, T(x + r * 0.5, h * 0.75, z - r * 0.2), lv, root, segs=10)
    sphere(name + "Leaf2", r * 0.7, T(x - r * 0.45, h * 0.78, z + r * 0.3), lv, root, segs=10)
    sphere(name + "Leaf3", r * 0.6, T(x, h * 0.95, z), lv, root, segs=10)


def lamp(root, name, x, z, h=7.5):
    pole = M("lamppole", "#2f3640", 0.4, 0.6)
    C(name + "Pole", 0.18, h, (x, h / 2, z), pole, root, segs=12)
    C(name + "Foot", 0.45, 0.6, (x, 0.3, z), pole, root, segs=12)
    C(name + "Cap", 0.6, 0.3, (x, h + 0.9, z), pole, root, segs=12, r2=0.2)
    C(name + "Bulb", 0.42, 0.8, (x, h + 0.35, z), M("bulb", "#fff1c9", 0.3, emit="#ffd98a", es=3.0), root, segs=12)


def kid_picture(root, name, pos, face_axis, seed, scale=1.0):
    """'Missing kid' poster: white sheet, a kid's portrait in simple shapes (hair, face, eyes, smile, shirt). No text."""
    rnd = random.Random(seed)
    skin = ["#f0c7a6", "#c68b62", "#8d5a3b", "#e3b48f", "#6b4430"][seed % 5]
    hair = ["#2b1d14", "#e8c46a", "#121318", "#9a4b2a", "#3b2a6a"][(seed * 3) % 5]
    shirt = ["#e05a5a", "#4a8fe0", "#5fbf6a", "#f2b33d", "#9b6ad6"][(seed * 7) % 5]
    x, y, z = pos
    s = scale
    paper = M("paper", "#f7f3e8", 0.85)
    fx = 0.04 if face_axis == "z" else 0.0

    def P(n, size, dx, dy, d, m):
        if face_axis == "z":
            B(name + n, (size[0] * s, size[1] * s, 0.04), (x + dx * s, y + dy * s, z + d), m, root, bevel=0.0)
        else:
            B(name + n, (0.04, size[1] * s, size[0] * s), (x + d, y + dy * s, z + dx * s), m, root, bevel=0.0)
    P("Sheet", (1.6, 2.1), 0, 0, 0.0, paper)
    P("Bg", (1.3, 1.3), 0, 0.25, 0.03, M("posterbg", "#bcd6ef", 0.8))
    P("Shirt", (1.0, 0.35), 0, -0.25, 0.06, M("shirt_" + shirt.lstrip("#"), shirt, 0.8))
    P("Face", (0.62, 0.62), 0, 0.27, 0.07, M("skin_" + skin.lstrip("#"), skin, 0.7))
    P("Hair", (0.7, 0.22), 0, 0.62, 0.09, M("hair_" + hair.lstrip("#"), hair, 0.8))
    dark = M("ink", "#1b1c22", 0.6)
    for sx in (-1, 1):
        P(f"Eye{sx}", (0.08, 0.13), sx * 0.13, 0.32, 0.1, dark)
    P("Mouth", (0.24, 0.05), 0, 0.12, 0.1, dark)
    for i in range(3):  # 'text lines' are plain bars, not letters
        P(f"Line{i}", (1.1 - 0.25 * i, 0.07), 0, -0.6 - 0.16 * i, 0.03, M("posterline", "#9aa0aa", 0.8))
    _ = rnd, fx


# ------------------------------------------------------------------ the giant gold Max statue
def max_statue(root, x, z, scale=3.4, base_y=0.7):
    """Imports the Max cast mesh, poses it (fist up, hand on hip, right boot forward on a rock) and gilds it."""
    keep = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets", "cast", "max.glb"))
    new = [o for o in bpy.data.objects if o not in keep]
    top = next(o for o in new if o.parent is None)
    g, g2 = GOLD(), GOLD2()
    for o in new:
        if o.type == "MESH":
            nm = o.data.materials[0].name if o.data.materials else ""
            dark = any(k in o.name for k in ("Sole", "Outsole", "Trim", "Band", "Cuff", "Ring", "Button"))
            o.data.materials.clear()
            o.data.materials.append(g2 if dark else g)
            _ = nm
    objs = {o.name.split(".")[0]: o for o in new}
    D = math.radians
    objs["RightArm"].rotation_mode = "XYZ"
    objs["RightArm"].rotation_euler = (D(-165), 0, D(-12))   # fist raised
    objs["LeftArm"].rotation_euler = (D(-6), D(-26), 0)       # hand to the hip
    objs["RightLeg"].rotation_euler = (D(-24), 0, 0)          # big boot forward
    objs["LeftLeg"].rotation_euler = (D(8), 0, 0)
    top.scale = (scale,) * 3
    top.location = T(x, base_y, z)
    top.name = "MaxStatue"
    top.parent = root
    bpy.context.view_layer.update()
    # where the forward boot ended up (world, Blender coords)
    sh = objs["RightShoe"]
    from mathutils import Vector
    pts = [sh.matrix_world @ Vector(c) for c in sh.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


# square benches (Three x, z, turn): only spots no shot walks through (the one by Max's feather in s02, two far back)
BENCHES = ((-7, 12, 0), (-28, -12, 90), (28, -12, -90))


def square(name="square"):
    r6.reset()
    root = empty("p1v4_square")
    pav = M("paving", "#d9cbb2", 0.85)
    pav2 = M("paving2", "#c4b394", 0.85)
    curb = M("curb", "#a8a29a", 0.7)
    grass = M("grass", "#6fbf55", 0.95)
    road = M("asphalt", "#4a4d57", 0.9)
    # ground: plaza paving with a border band; streets round it; far ground
    B("Plaza", (84, 0.2, 84), (0, -0.1, 0), pav, root, bevel=0.0)
    for i in range(-4, 5):  # radial-ish paving bands (darker stripes)
        B(f"PaveBandX{i}", (84, 0.02, 0.5), (0, 0.005, i * 9.0), pav2, root, bevel=0.0)
        B(f"PaveBandZ{i}", (0.5, 0.02, 84), (i * 9.0, 0.006, 0), pav2, root, bevel=0.0)
    B("Far", (400, 0.2, 400), (0, -0.25, 0), road, root, bevel=0.0)
    for sx in (-1, 1):
        B(f"Curb{sx}", (0.6, 0.3, 84), (sx * 42, 0.05, 0), curb, root, bevel=0.05)
        B(f"CurbZ{sx}", (84, 0.3, 0.6), (0, 0.05, sx * 42), curb, root, bevel=0.05)
    # statue dais + statue + the hatch under the boot
    sx_, sz_ = 0.0, -12.0
    C("Dais", 7.5, 0.7, (sx_, 0.35, sz_), M("stone", "#e8e0cf", 0.6), root, segs=40)
    C("DaisRim", 7.8, 0.25, (sx_, 0.12, sz_), M("stone_dark", "#b9ae98", 0.7), root, segs=40)
    C("Plinth", 3.6, 2.4, (sx_, 1.9, sz_ - 1.0), M("stone", "#e8e0cf", 0.6), root, segs=8)
    C("PlinthCap", 3.9, 0.35, (sx_, 3.2, sz_ - 1.0), M("stone_dark", "#b9ae98", 0.7), root, segs=8)
    star("PlinthStar", 1.0, 0.45, 0.2, T(sx_, 1.9, sz_ + 2.48), GOLD(), root)
    lo, hi = max_statue(root, sx_, sz_ - 1.0, scale=3.3, base_y=3.35)
    # rock under the forward boot (front edge of the plinth) so the boot overhangs the dais
    bx = (lo.x + hi.x) / 2
    boot_front_tz = -lo.y   # Three z of the toe
    boot_bottom = lo.z
    B("BootRock", (3.4, max(0.3, boot_bottom - 0.7 + 0.2), 2.6), (bx, 0.7 + max(0.3, boot_bottom - 0.7 + 0.2) / 2 - 0.1, boot_front_tz - 1.6),
      M("rock", "#b8b0a2", 0.8), root, bevel=0.4)
    hx, hz = bx, boot_front_tz + 1.9    # the hatch: on the dais, just in front of / under the boot toe
    B("HatchHole", (2.7, 0.06, 2.7), (hx, 0.76, hz), M("hole", "#0d0e12", 0.9), root, bevel=0.0)
    B("HatchRim", (3.2, 0.12, 3.2), (hx, 0.71, hz), M("stone_dark", "#b9ae98", 0.7), root, bevel=0.03)
    for i, (dx, dz) in enumerate(((0, 1.25), (0, -1.25), (1.25, 0), (-1.25, 0))):  # rim lip (the hole reads as deep)
        B(f"HatchLip{i}", (2.7 if dx == 0 else 0.25, 0.14, 0.25 if dx == 0 else 2.7), (hx + dx, 0.76, hz + dz), M("hole_wall", "#2a2a30", 0.9), root, bevel=0.0)
    # fountain (left of the statue)
    fx, fz = -14.0, -3.0
    stn = M("stone", "#e8e0cf", 0.6)
    C("FountainBasin", 5.4, 1.4, (fx, 0.7, fz), stn, root, segs=40)
    C("FountainWater", 4.9, 0.1, (fx, 1.25, fz), M("water", "#5fb8e8", 0.08, 0.1, emit="#3f8fc8", es=0.25), root, segs=40, bevel=0.0)
    torus("FountainLip", 5.3, 0.28, T(fx, 1.45, fz), stn, root, segs=(48, 8))
    C("FountainCol", 0.8, 4.2, (fx, 3.2, fz), stn, root, segs=16)
    C("FountainBowl", 2.4, 0.5, (fx, 4.6, fz), stn, root, segs=24, r2=1.4)
    C("FountainBowlW", 2.1, 0.08, (fx, 4.86, fz), M("water", "#5fb8e8", 0.08, 0.1, emit="#3f8fc8", es=0.25), root, segs=24, bevel=0.0)
    C("FountainTop", 0.45, 1.6, (fx, 5.6, fz), stn, root, segs=12)
    sphere("FountainBall", 0.6, T(fx, 6.5, fz), GOLD(), root, segs=14)
    spray = M("spray", "#d8f0ff", 0.1, emit="#bfe6ff", es=0.6)
    for i in range(8):  # falling water sheets (simple tapered columns)
        a = i * math.pi / 4
        C(f"Spray{i}", 0.12, 2.9, (fx + math.cos(a) * 2.2, 3.35, fz + math.sin(a) * 2.2), spray, root, segs=8, bevel=0.0, r2=0.22)
    # second fountain mirror on the right (the square is symmetric round the statue)
    # loudspeaker poles (town speakers): grey pole, junction box, three horn speakers
    for k, (px, pz) in enumerate(((-19, -15), (19, -15), (-21, 9), (21, 9))):
        pole = M("speakerpole", "#7d8696", 0.45, 0.5)
        C(f"SpkPole{k}", 0.25, 12, (px, 6, pz), pole, root, segs=12)
        C(f"SpkFoot{k}", 0.6, 0.6, (px, 0.3, pz), pole, root, segs=12)
        B(f"SpkBox{k}", (0.9, 1.3, 0.6), (px, 3.2, pz + 0.4), M("speakerbox", "#5d6676", 0.5, 0.3), root, bevel=0.1)
        for j, ang in enumerate((0, 120, 240)):
            a = math.radians(ang + (45 if px > 0 else -45))
            hx2, hz2 = px + math.sin(a) * 0.9, pz + math.cos(a) * 0.9
            ob = cyl(f"SpkHorn{k}_{j}", 0.95, 1.6, T(hx2, 11.2 - j * 0.0, hz2), M("speakerhorn", "#e8ecf2", 0.4, 0.2), root,
                     segs=16, bevel=0.03, radius2=0.25, axis="Y")
            ob.rotation_euler = (math.radians(-8), 0, math.radians(-ang - (45 if px > 0 else -45)))
            cyl(f"SpkHornIn{k}_{j}", 0.75, 0.1, T(hx2 + math.sin(a) * 0.75, 11.2, hz2 + math.cos(a) * 0.75), M("speakerin", "#2a2e36", 0.6), root,
                segs=16, bevel=0.0, axis="Y").rotation_euler = (math.radians(-8), 0, math.radians(-ang - (45 if px > 0 else -45)))
    # lamps with missing-kid posters
    seed = 0
    for k, (lx, lz) in enumerate(((-8, 6), (8, 6), (-24, -4), (24, -4), (-10, -24), (10, -24), (-30, 18), (30, 18))):
        lamp(root, f"Lamp{k}", lx, lz)
        face = "z"
        kid_picture(root, f"Poster{k}a", (lx, 4.3, lz + 0.22), face, seed); seed += 1
        if k < 4:
            kid_picture(root, f"Poster{k}b", (lx, 6.6, lz + 0.22), face, seed, scale=0.85); seed += 1
    # benches, planters, trees, flower beds
    wood = M("wood", "#a8743e", 0.8)
    iron = M("iron", "#2f3640", 0.5, 0.5)
    for k, (bx2, bz2, rot) in enumerate(BENCHES):
        o = empty(f"Bench{k}", (0, 0, 0), root)
        box(f"BenchSeat{k}", (3.6, 1.0, 0.25), (0, 0, 1.3), wood, o, bevel=0.06)
        box(f"BenchBack{k}", (3.6, 0.2, 0.9), (0, 0.5, 2.0), wood, o, bevel=0.06)
        for s in (-1, 1):
            box(f"BenchLeg{k}{s}", (0.2, 1.0, 1.3), (s * 1.5, 0.1, 0.65), iron, o, bevel=0.04)
        o.location = T(bx2, 0, bz2)
        o.rotation_euler = (0, 0, math.radians(rot))
    for k, (tx, tz) in enumerate(((-32, -26), (32, -26), (-34, 2), (34, 2), (-32, 28), (32, 28), (-20, 30), (20, 30), (-18, -30), (18, -30))):
        B(f"Planter{k}", (3.4, 1.0, 3.4), (tx, 0.5, tz), M("planter", "#b5a892", 0.7), root, bevel=0.15)
        B(f"PlanterSoil{k}", (3.0, 0.1, 3.0), (tx, 1.0, tz), M("soil", "#5a3e2a", 0.9), root, bevel=0.0)
        tree(root, f"Tree{k}", tx, tz, h=8 + (k % 3), r=2.4 + (k % 2) * 0.4, col=["#5fae4a", "#4f9e3e", "#6dbb52"][k % 3])
    for k, (fx2, fz2, w2) in enumerate(((-24, 24, 8), (24, 24, 8), (-38, -6, 4), (38, -6, 4))):
        B(f"FlowerBed{k}", (w2, 0.6, 2.2), (fx2, 0.3, fz2), M("planter", "#b5a892", 0.7), root, bevel=0.1)
        B(f"FlowerGrass{k}", (w2 - 0.4, 0.2, 1.8), (fx2, 0.65, fz2), grass, root, bevel=0.0)
        for i in range(int(w2 * 1.5)):
            c = ["#ff6b8a", "#ffd34d", "#ffffff", "#c38bff"][i % 4]
            sphere(f"Flower{k}_{i}", 0.22, T(fx2 - w2 / 2 + 0.5 + i * (w2 - 1) / (w2 * 1.5), 0.95, fz2 + (0.5 if i % 2 else -0.5)),
                   M("flower_" + c.lstrip("#"), c, 0.6), root, segs=8)
    # buildings round the square: back row (town hall in the middle), two side rows, a front row (reverse angles)
    pal = [("#e8a86a", "#fff2dc"), ("#7fb6e0", "#f2f6fa"), ("#e57f7f", "#fff0e6"), ("#9fd08a", "#f4faee"), ("#c9a3e0", "#f8f0fc"),
           ("#f2d36b", "#fffaf0"), ("#86d0c8", "#f0fbfa"), ("#f0a0c0", "#fff2f8")]
    awn = [("#e05a5a", "#ffffff"), ("#3f8fd8", "#ffffff"), ("#5fbf6a", "#ffffff"), ("#f2b33d", "#ffffff")]
    xs = [-44, -32, -22, 22, 32, 44]
    for i in range(len(xs) - 1):
        if xs[i] == -22:
            continue
        c, t = pal[i % len(pal)]
        building(root, f"BkBld{i}", xs[i] + 0.2, xs[i + 1] - 0.2, -44, 10, 16 + (i * 5) % 9, c, t, seed=i, face=1, awning=awn[i % 4])
    # town hall (behind the statue): columns, steps, a clock face (ticks only) and a gable
    th = M("townhall", "#f3ead8", 0.6)
    B("HallBody", (44, 18, 12), (0, 9, -50), th, root, bevel=0.15)
    B("HallGable", (46, 1.2, 13), (0, 18.4, -50), M("trim_d", "#c9b994", 0.6), root, bevel=0.15)
    for i in range(8):
        C(f"HallCol{i}", 0.8, 13, (-14 + i * 4, 7.6, -43.2), th, root, segs=16)
    for i in range(3):
        B(f"HallStep{i}", (34, 0.4, 1.4), (0, 0.2 + i * 0.4, -41 - i * 1.0), M("stone", "#e8e0cf", 0.6), root, bevel=0.05)
    B("HallDoor", (5, 8, 0.4), (0, 4.6, -43.9), M("door", "#6b4630", 0.6), root, bevel=0.05)
    C("Clock", 2.4, 0.4, (0, 22.5, -44.2), M("clockface", "#fffaf0", 0.5), root, segs=32).rotation_euler = (math.radians(90), 0, 0)
    for i in range(12):
        a = i * math.pi / 6
        B(f"ClockTick{i}", (0.18, 0.5, 0.1), (math.sin(a) * 1.9, 22.5 + math.cos(a) * 1.9, -43.95), M("ink", "#1b1c22", 0.6), root, bevel=0.0,
          rot=(0, math.degrees(a), 0))
    B("ClockHandH", (0.2, 1.3, 0.1), (0, 22.9, -43.9), M("ink", "#1b1c22", 0.6), root, bevel=0.0)
    B("ClockTower", (8, 8, 8), (0, 22, -50), th, root, bevel=0.15)
    B("ClockRoof", (9, 1, 9), (0, 26.5, -50), M("roof", "#c9574a", 0.7), root, bevel=0.2)
    for sx in (-1, 1):
        zs = [-38, -26, -14, -2, 10, 22, 34]
        for i in range(len(zs) - 1):
            c, t = pal[(i * 3 + (sx > 0)) % len(pal)]
            building(root, f"SdBld{sx}_{i}", zs[i] + 0.2, zs[i + 1] - 0.2, sx * 44, 10, 14 + (i * 7 + (sx > 0) * 3) % 10, c, t, seed=20 + i + (sx > 0) * 10,
                     face=-sx, awning=awn[(i + (sx > 0)) % 4], axis="x")
    xs = [-44, -30, -16, -4, 8, 20, 32, 44]
    for i in range(len(xs) - 1):
        c, t = pal[(i + 5) % len(pal)]
        building(root, f"FrBld{i}", xs[i] + 0.2, xs[i + 1] - 0.2, 44, 10, 14 + (i * 4) % 8, c, t, seed=40 + i, face=-1, awning=awn[(i + 2) % 4])
    r6.export(os.path.join(OUT, f"{name}.glb"))
    hz_out = (hx, 0.7, hz)
    print(f"square: hatch at Three ({hx:.2f}, 0.7, {hz:.2f}); boot toe z {boot_front_tz:.2f}, bottom {boot_bottom:.2f}")
    return hz_out


# ------------------------------------------------------------------ bedrooms
def room(name, wall, wall2, floorc, bedc, blanket, seed, theo=False):
    """Kid's bedroom, open front (camera side +z), back wall at z=-9 with a window (x -6.5..-1.5, y 3.8..9.4), bed back-right
    (headboard on the back wall, mattress top y 2.0), nightstand + lamp, desk, shelf, rug, picture frames (no text).
    Outside the window: a roof ledge (y 3.2, Gloom stands on it), neighbour houses, trees, a moon (night) / sun."""
    r6.reset()
    root = empty("p1v4_" + name)
    wm, wm2 = M("wall_" + wall.lstrip("#"), wall, 0.85), M("wall_" + wall2.lstrip("#"), wall2, 0.85)
    fl = M("wood", floorc, 0.7)
    trim = M("trim_w", "#f4efe6", 0.6)
    H = 15.0
    B("Floor", (24, 0.3, 22), (0, -0.15, 0), fl, root, bevel=0.0)
    for i in range(-5, 6):  # floorboards
        B(f"Board{i}", (0.06, 0.02, 22), (i * 2.0, 0.005, 0), M("board", "#8a5a32", 0.8), root, bevel=0.0)
    # back wall with the window opening
    wx0, wx1, wy0, wy1, wz = -6.5, -1.5, 3.8, 9.4, -9.0
    B("BackL", (12 - 6.5 + 0.0, H, 0.6), ((-12 + wx0) / 2, H / 2, wz - 0.3), wm, root, bevel=0.0)
    B("BackR", (12 - wx1, H, 0.6), ((12 + wx1) / 2, H / 2, wz - 0.3), wm, root, bevel=0.0)
    B("BackBot", (wx1 - wx0, wy0, 0.6), ((wx0 + wx1) / 2, wy0 / 2, wz - 0.3), wm, root, bevel=0.0)
    B("BackTop", (wx1 - wx0, H - wy1, 0.6), ((wx0 + wx1) / 2, (H + wy1) / 2, wz - 0.3), wm, root, bevel=0.0)
    B("Wainscot", (24, 3.0, 0.2), (0, 1.5, wz + 0.05), wm2, root, bevel=0.0)
    B("Skirting", (24, 0.4, 0.3), (0, 0.2, wz + 0.1), trim, root, bevel=0.02)
    for sx in (-1, 1):
        B(f"Side{sx}", (0.6, H, 22), (sx * 12.3, H / 2, 2.0), wm, root, bevel=0.0)
        B(f"SideWain{sx}", (0.2, 3.0, 22), (sx * 12.0, 1.5, 2.0), wm2, root, bevel=0.0)
    # window frame, sill, mullions, curtains
    wc = (wx0 + wx1) / 2
    for nm, sz, p in (("WinFrameT", (5.6, 0.4, 0.8), (wc, wy1 + 0.15, wz)), ("WinFrameB", (6.0, 0.4, 1.2), (wc, wy0 - 0.15, wz + 0.2)),
                      ("WinFrameL", (0.4, 6.0, 0.8), (wx0 - 0.15, (wy0 + wy1) / 2, wz)), ("WinFrameR", (0.4, 6.0, 0.8), (wx1 + 0.15, (wy0 + wy1) / 2, wz)),
                      ("WinMullV", (0.2, 5.6, 0.3), (wc, (wy0 + wy1) / 2, wz - 0.5)), ("WinMullH", (5.0, 0.2, 0.3), (wc, (wy0 + wy1) / 2 + 0.6, wz - 0.5))):
        B(nm, sz, p, trim, root, bevel=0.04)
    cur = M("curtain_" + bedc.lstrip("#"), bedc, 0.9)
    for sx, x in ((-1, wx0 - 0.9), (1, wx1 + 0.9)):
        for i in range(3):
            B(f"Curtain{sx}_{i}", (0.55, 7.0, 0.35), (x + sx * (i - 1) * 0.45, 6.9, wz + 0.45 + (i % 2) * 0.12), cur, root, bevel=0.15)
    B("CurtainRod", (8.4, 0.18, 0.18), (wc, 10.5, wz + 0.5), M("iron", "#2f3640", 0.5, 0.5), root, bevel=0.03)
    # outside: roof ledge under the window, more house wall, night neighbourhood
    rf = M("roof_out", "#5a5f6e", 0.8)
    B("OutRoof", (14, 0.5, 5), (wc, 3.0, wz - 3.0), rf, root, bevel=0.05, rot=(-12, 0, 0))
    B("OutWall", (30, 3.2, 0.6), (0, 1.6, wz - 0.9), wm, root, bevel=0.0)
    gut = M("gutter", "#d0d4da", 0.4, 0.4)
    B("Gutter", (14, 0.3, 0.3), (wc, 2.4, wz - 5.5), gut, root, bevel=0.05)
    rnd = random.Random(seed)
    cols = ["#7f9cc8", "#c8a07f", "#9fc89a", "#c89fb8"]
    for i in range(5):
        hx = -26 + i * 13 + rnd.uniform(-2, 2)
        hh = 9 + rnd.uniform(0, 5)
        B(f"NbHouse{i}", (10, hh, 8), (hx, hh / 2 - 2.0, -40), M("nb_" + cols[i % 4].lstrip("#"), cols[i % 4], 0.85), root, bevel=0.1)
        B(f"NbRoof{i}", (11, 1.2, 9), (hx, hh - 1.4, -40), M("roof", "#c9574a", 0.7), root, bevel=0.2)
        for j in range(2):
            B(f"WinLitNb{i}_{j}", (1.6, 2.0, 0.1), (hx - 2 + j * 4, hh * 0.55, -35.9), M("winlit", "#ffd58a", 0.5, emit="#ffc56a", es=1.6), root, bevel=0.0)
            B(f"NbWin{i}_{j}", (1.8, 2.2, 0.08), (hx - 2 + j * 4, hh * 0.55, -35.95), M("glass", "#8fb4d6", 0.15, 0.2), root, bevel=0.0)
        tree(root, f"NbTree{i}", hx + 6.5, -30, h=9, r=2.6, col="#4f9e3e")
    B("Yard", (90, 0.2, 40), (0, -3.0, -32), M("grass", "#5fae4a", 0.95), root, bevel=0.0)
    sphere("Moon", 4.0, T(-34, 36, -150), M("moon", "#fff8e0", 0.5, emit="#fff4d0", es=2.5), root, segs=24)
    # bed (back-right): headboard on the back wall, mattress top y 2.0, pillow at the head (z ~ -7.6)
    bx0, bx1, bz0, bz1 = 1.5, 7.5, -8.7, -1.5
    bcx = (bx0 + bx1) / 2
    wood2 = M("bedwood", "#b07a48", 0.7)
    B("BedFrame", (bx1 - bx0 + 0.4, 1.0, bz1 - bz0), (bcx, 0.8, (bz0 + bz1) / 2), wood2, root, bevel=0.12)
    for lx in (bx0, bx1):
        for lz in (bz0 + 0.3, bz1 - 0.3):
            B(f"BedLeg{lx}{lz}", (0.5, 0.4, 0.5), (lx, 0.2, lz), wood2, root, bevel=0.08)
    B("Headboard", (bx1 - bx0 + 0.6, 4.4, 0.5), (bcx, 2.6, bz0 - 0.1), wood2, root, bevel=0.2)
    B("Footboard", (bx1 - bx0 + 0.6, 2.4, 0.4), (bcx, 1.4, bz1 + 0.05), wood2, root, bevel=0.15)
    B("Mattress", (bx1 - bx0 - 0.2, 0.7, bz1 - bz0 - 0.5), (bcx, 1.65, (bz0 + bz1) / 2 - 0.1), M("sheet", "#f4f6fa", 0.85), root, bevel=0.25)
    if theo:  # Theo's bed: blanket thrown back, pillow dented, nobody in it
        B("Blanket", (bx1 - bx0, 0.45, 3.2), (bcx, 2.05, bz1 - 2.0), M("blanket_" + blanket.lstrip("#"), blanket, 0.9), root, bevel=0.2, rot=(4, 0, 0))
        B("BlanketFold", (bx1 - bx0, 0.5, 0.9), (bcx, 2.3, bz1 - 3.7), M("blanket_" + blanket.lstrip("#"), blanket, 0.9), root, bevel=0.22)
    else:  # Kai sits up in it: blanket over the lower half
        B("Blanket", (bx1 - bx0, 0.5, 4.2), (bcx, 2.05, bz1 - 2.3), M("blanket_" + blanket.lstrip("#"), blanket, 0.9), root, bevel=0.22)
    B("Pillow", (3.6, 0.7, 1.4), (bcx, 2.25, bz0 + 0.95), M("pillow", "#ffffff", 0.85), root, bevel=0.3)
    # nightstand + lamp (+ the bat hangout on the sill), desk + chair (left), shelf, rug, frames
    B("Nightstand", (2.2, 2.4, 2.0), (9.6, 1.2, -7.6), wood2, root, bevel=0.12)
    B("NightDrawer", (1.8, 0.8, 0.1), (9.6, 1.5, -6.55), M("drawer", "#c99a62", 0.7), root, bevel=0.05)
    C("LampBase", 0.4, 1.2, (9.6, 3.0, -7.8), M("lampbase", "#2f3640", 0.5), root, segs=12)
    C("LampShade", 0.9, 1.1, (9.6, 4.1, -7.8), M("lampshade", "#ffe7b0", 0.7, emit="#ffd28a", es=1.2), root, segs=16, r2=0.6)
    B("Desk", (5.5, 0.4, 2.6), (-9.0, 3.0, -3.0), wood2, root, bevel=0.08, rot=(0, 90, 0))
    for dz in (-5.4, -0.6):
        B(f"DeskLeg{dz}", (2.4, 2.9, 0.3), (-9.0, 1.45, dz), wood2, root, bevel=0.06)
    B("DeskBook", (1.2, 0.4, 0.9), (-9.3, 3.4, -4.2), M("book_r", "#d84a4a", 0.7), root, bevel=0.05)
    B("DeskBook2", (1.1, 0.35, 0.8), (-9.2, 3.75, -4.1), M("book_b", "#4a7ad8", 0.7), root, bevel=0.05)
    B("Chair", (2.0, 0.4, 2.0), (-7.0, 1.9, -3.0), M("chair", "#e05a5a", 0.6), root, bevel=0.1)
    B("ChairBack", (0.3, 2.4, 2.0), (-6.1, 3.1, -3.0), M("chair", "#e05a5a", 0.6), root, bevel=0.1)
    for dx, dz in ((-7.8, -3.8), (-7.8, -2.2), (-6.2, -3.8), (-6.2, -2.2)):
        B(f"ChairLeg{dx}{dz}", (0.25, 1.8, 0.25), (dx, 0.9, dz), M("iron", "#2f3640", 0.5, 0.5), root, bevel=0.04)
    B("Shelf", (0.6, 0.3, 5.0), (-11.7, 8.0, -3.0), wood2, root, bevel=0.05)
    toys = ["#ffd34d", "#5fbf6a", "#3f8fd8", "#e05a5a"]
    for i, c in enumerate(toys):
        B(f"Toy{i}", (0.8, 0.9 + (i % 2) * 0.5, 0.8), (-11.6, 8.6 + (i % 2) * 0.25, -4.8 + i * 1.2), M("toy_" + c.lstrip("#"), c, 0.5), root, bevel=0.15)
    star("ShelfStar", 0.45, 0.2, 0.2, T(-11.5, 9.4, -1.0), M("toy_ffd34d", "#ffd34d", 0.5), root, rot=(90, 0, 90))
    B("Rug", (7.0, 0.06, 5.0), (-1.5, 0.03, 0.5), M("rug_" + bedc.lstrip("#"), bedc, 0.95), root, bevel=0.0)
    B("RugIn", (5.6, 0.07, 3.6), (-1.5, 0.035, 0.5), M("rug_in", "#f4efe6", 0.95), root, bevel=0.0)
    # picture frames (a rocket, a planet), no text
    fr = M("frame_d", "#3a2a1a", 0.6)
    B("FrameA", (3.2, 3.8, 0.2), (6.5, 9.6, wz + 0.1), fr, root, bevel=0.05)
    B("FrameAIn", (2.8, 3.4, 0.05), (6.5, 9.6, wz + 0.22), M("pic_sky", "#1f3a6e", 0.8), root, bevel=0.0)
    B("RocketBody", (0.6, 1.8, 0.05), (6.5, 9.6, wz + 0.27), M("pic_white", "#f4f6fa", 0.7), root, bevel=0.0)
    B("RocketNose", (0.4, 0.4, 0.05), (6.5, 10.65, wz + 0.27), M("pic_red", "#e05a5a", 0.7), root, bevel=0.0, rot=(0, 0, 45))
    B("RocketFlame", (0.5, 0.6, 0.05), (6.5, 8.4, wz + 0.27), M("pic_orange", "#ff9f43", 0.7), root, bevel=0.0)
    B("FrameB", (3.0, 3.0, 0.2), (11.9, 8.5, 1.0), fr, root, bevel=0.05, rot=(0, 90, 0))
    B("FrameBIn", (2.6, 2.6, 0.05), (11.78, 8.5, 1.0), M("pic_sky", "#1f3a6e", 0.8), root, bevel=0.0, rot=(0, 90, 0))
    sphere("PlanetPic", 0.8, T(11.72, 8.5, 1.0), M("pic_orange", "#ff9f43", 0.7), root, segs=12, scale=(0.15, 1, 1))
    if theo:  # Theo's room: a walkie charger on the nightstand (no walkie) and a soccer ball
        B("Charger", (0.9, 0.3, 0.7), (9.3, 2.55, -7.2), M("charger", "#2f3640", 0.5), root, bevel=0.05)
        sphere("Ball", 0.8, T(-4.5, 0.8, -6.5), M("ball", "#ffffff", 0.6), root, segs=14)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ Max's lair (under the statue)
def lair(name="lair"):
    r6.reset()
    root = empty("p1v4_lair")
    W, H = 40.0, 18.0
    tile1, tile2 = M("lairtile1", "#e9c46a", 0.35, 0.6), M("lairtile2", "#b8862e", 0.35, 0.6)
    B("Floor", (W, 0.3, 34), (0, -0.15, -6), tile2, root, bevel=0.0)
    for i in range(-10, 10):
        for j in range(-11, 6):
            if (i + j) % 2 == 0:
                B(f"Tile{i}_{j}", (2.0, 0.04, 2.0), (i * 2 + 1, 0.01, j * 2 + 1), tile1, root, bevel=0.0)
    wallm = M("lairwall", "#7a5a2a", 0.6, 0.3)
    panel = M("lairpanel", "#a8782e", 0.4, 0.7)
    B("Back", (W, H, 0.8), (0, H / 2, -22.4), wallm, root, bevel=0.0)
    for sx in (-1, 1):
        B(f"Side{sx}", (0.8, H, 34), (sx * (W / 2 + 0.4), H / 2, -6), wallm, root, bevel=0.0)
        for k in range(6):
            B(f"SidePanel{sx}_{k}", (0.2, 10, 4.2), (sx * (W / 2 - 0.05), 6, -19 + k * 5.0), panel, root, bevel=0.1)
    for k in range(8):
        B(f"BackPanel{k}", (4.2, 10, 0.2), (-17.5 + k * 5.0, 6, -21.95), panel, root, bevel=0.1)
    B("Cornice", (W, 0.8, 0.6), (0, 12.4, -21.8), GOLD(), root, bevel=0.1)
    B("Skirting", (W, 0.8, 0.4), (0, 0.4, -21.8), GOLD(), root, bevel=0.06)
    # posters of Max (portraits in simple shapes; no text)
    skin = M("maxskin", "#f0c39e", 0.6)
    hair = M("maxhair", "#fff6dc", 0.5)
    fr = GOLD()
    for k, (px, pz, ax) in enumerate(((-12.5, -21.8, "z"), (12.5, -21.8, "z"), (-19.8, -12, "x"), (19.8, -12, "x"), (-19.8, 0, "x"))):
        sgn = 1 if ax == "z" else (1 if px < 0 else -1)

        def P(n, size, dx, dy, d, m, bev=0.0):
            if ax == "z":
                B(f"Poster{k}{n}", (size[0], size[1], 0.1), (px + dx, 8.5 + dy, pz + d), m, root, bevel=bev)
            else:
                B(f"Poster{k}{n}", (0.1, size[1], size[0]), (px + sgn * d, 8.5 + dy, pz + dx), m, root, bevel=bev)
        P("Frame", (5.2, 6.4), 0, 0, 0.0, fr, 0.05)
        P("Bg", (4.6, 5.8), 0, 0, 0.1, M("posterbg_gold", "#ffe9a8", 0.6, emit="#ffd25a", es=0.3))
        P("Body", (3.2, 1.8), 0, -1.9, 0.2, M("maxsuit", "#f2c14e", 0.5))
        P("Emblem", (0.9, 0.9), 0, -1.7, 0.3, M("maxemblem", "#fff6dc", 0.4, emit="#fff2c0", es=0.8))
        P("Face", (2.0, 2.0), 0, 0.5, 0.25, skin)
        P("Hair", (2.4, 0.8), 0, 1.75, 0.3, hair)
        for sx in (-1, 1):
            P(f"Spike{sx}", (0.6, 0.8), sx * 0.8, 2.25, 0.32, hair)
            P(f"Eye{sx}", (0.22, 0.34), sx * 0.45, 0.65, 0.35, M("ink", "#1b1c22", 0.6))
        P("Smile", (0.9, 0.16), 0, 0.0, 0.35, M("ink", "#1b1c22", 0.6))
        P("Sparkle", (0.5, 0.5), 1.6, 2.2, 0.32, M("sparkle", "#ffffff", 0.3, emit="#ffffff", es=1.5))
    # big gold star emblem on the back wall (glows)
    star("WallStar", 3.0, 1.3, 0.5, T(0, 9.0, -21.6), M("starglow", "#ffe08a", 0.3, 0.5, emit="#ffc84a", es=1.6), root)
    torus("WallStarRing", 3.9, 0.25, T(0, 9.0, -21.7), GOLD(), root, rot=(90, 0, 0), segs=(48, 8))
    # trophy shelves (back + sides) with gold cups, stars, plaques
    shelfm = M("shelf", "#5a3e1e", 0.6)
    rnd = random.Random(4)

    def trophy(n, x, y, z, s=1.0):
        kind = rnd.randint(0, 2)
        C(n + "Base", 0.5 * s, 0.4 * s, (x, y + 0.2 * s, z), M("trophybase", "#3a2a1a", 0.5), root, segs=10)
        if kind == 0:  # cup with handles
            C(n + "Stem", 0.14 * s, 0.7 * s, (x, y + 0.75 * s, z), GOLD(), root, segs=10)
            C(n + "Cup", 0.6 * s, 1.0 * s, (x, y + 1.55 * s, z), GOLD(), root, segs=16, r2=0.3 * s)
            for sx in (-1, 1):
                torus(n + f"Handle{sx}", 0.25 * s, 0.06 * s, T(x + sx * 0.6 * s, y + 1.6 * s, z), GOLD(), root, rot=(90, 0, 0), segs=(16, 6))
        elif kind == 1:  # star on a post
            C(n + "Post", 0.12 * s, 0.9 * s, (x, y + 0.85 * s, z), GOLD(), root, segs=8)
            star(n + "Star", 0.6 * s, 0.26 * s, 0.18 * s, T(x, y + 1.65 * s, z), GOLD(), root)
        else:  # a little gold Max figure (block body)
            B(n + "Fig", (0.7 * s, 1.2 * s, 0.4 * s), (x, y + 1.0 * s, z), GOLD(), root, bevel=0.06)
            B(n + "FigHead", (0.5 * s, 0.5 * s, 0.45 * s), (x, y + 1.9 * s, z), GOLD(), root, bevel=0.08)
            B(n + "FigArm", (0.22 * s, 0.9 * s, 0.22 * s), (x + 0.45 * s, y + 1.8 * s, z), GOLD(), root, bevel=0.05)
    for row, y in enumerate((3.0, 6.0)):
        for sx in (-1, 1):
            B(f"BkShelf{row}{sx}", (9.0, 0.35, 1.6), (sx * 13.5, y, -21.2), shelfm, root, bevel=0.05)
            for i in range(4):
                trophy(f"BkTr{row}{sx}{i}", sx * 13.5 - 3.3 + i * 2.2, y + 0.18, -21.2, 0.9)
    for sx in (-1, 1):
        for row, y in enumerate((2.5, 5.5)):
            B(f"SdShelf{row}{sx}", (1.6, 0.35, 10), (sx * 19.2, y, -4), shelfm, root, bevel=0.05)
            for i in range(4):
                trophy(f"SdTr{row}{sx}{i}", sx * 19.2, y + 0.18, -8 + i * 2.6, 0.9)
    # pedestals with big trophies along the walk, a red carpet, gold coin piles
    B("Carpet", (5, 0.06, 26), (-2, 0.04, -8), M("carpet", "#b8323a", 0.9), root, bevel=0.0)
    for sx in (-1, 1):
        B(f"CarpetEdge{sx}", (0.3, 0.07, 26), (-2 + sx * 2.5, 0.045, -8), GOLD(), root, bevel=0.0)
    for k, (px, pz) in enumerate(((-7, -16), (3, -16), (-7, 0), (-12, -8))):
        B(f"Pedestal{k}", (2.2, 3.0, 2.2), (px, 1.5, pz), M("marble", "#f3ead8", 0.4), root, bevel=0.1)
        trophy(f"BigTr{k}", px, 3.0, pz, 1.8)
    for k, (cx, cz) in enumerate(((-15, -18), (15, 4), (-16, 3))):
        for i in range(9):
            a = i * 2.4
            C(f"Coin{k}_{i}", 0.5, 0.18, (cx + math.cos(a) * (0.3 + i * 0.12), 0.1 + (8 - i) * 0.12, cz + math.sin(a) * (0.3 + i * 0.12)), GOLD(), root, segs=12)
    # stairs down from the hatch (left, against the side wall): treads from y 12 to 0
    st = M("stairs", "#8a6a3a", 0.6, 0.3)
    for i in range(12):
        B(f"Step{i}", (4.0, 0.5, 1.4), (-15.5, 12 - i * 1.0 - 0.25, -16 + i * 1.3), st, root, bevel=0.06)
        B(f"StepRiser{i}", (4.0, 1.0, 0.2), (-15.5, 12 - i * 1.0 - 0.5, -16 + i * 1.3 - 0.7), st, root, bevel=0.0)
    B("StairRail", (0.25, 0.25, 17.5), (-13.4, 9.0, -8.2), GOLD(), root, bevel=0.05, rot=(-37, 0, 0))
    for i in range(0, 12, 3):
        C(f"StairPost{i}", 0.12, 2.4, (-13.4, 12 - i * 1.0 + 0.95, -16 + i * 1.3), GOLD(), root, segs=8)
    # the glowing cage (right of centre): round platform, bars (the front arc of bars is the separate cage_door prop)
    cx, cz, R = 8.5, -11.0, 4.6
    C("CagePlat", R + 0.8, 0.6, (cx, 0.3, cz), M("cageplat", "#3a3f4a", 0.4, 0.6), root, segs=40)
    C("CageGlowFloor", R + 0.2, 0.08, (cx, 0.64, cz), M("cageglow", "#ffe7a0", 0.3, emit="#ffd25a", es=1.2), root, segs=40, bevel=0.0)
    C("CageTop", R + 0.5, 0.6, (cx, 9.4, cz), M("cagetop", "#3a3f4a", 0.4, 0.6), root, segs=40)
    C("CageTopGlow", R + 0.1, 0.1, (cx, 9.05, cz), M("cageglow", "#ffe7a0", 0.3, emit="#ffd25a", es=1.2), root, segs=40, bevel=0.0)
    C("CageCap", 1.2, 1.6, (cx, 10.4, cz), GOLD(), root, segs=16, r2=0.4)
    bar = M("cagebar", "#fff1c0", 0.3, 0.3, emit="#ffd25a", es=1.8)
    n = 26
    for i in range(n):
        a = 2 * math.pi * i / n
        if abs(math.atan2(math.sin(a), math.cos(a))) < math.radians(50):  # front arc (towards +z) is the door prop
            continue
        C(f"CageBar{i}", 0.12, 8.6, (cx + math.sin(a) * R, 4.85, cz + math.cos(a) * R), bar, root, segs=8, bevel=0.0)
    torus("CageRingMid", R, 0.12, T(cx, 4.8, cz), bar, root, segs=(64, 6))
    # a chain of the bars' glow spills onto the floor: a soft disc
    C("CageSpill", R + 3.0, 0.03, (cx, 0.03, cz), M("cagespill", "#ffcf6a", 0.9, emit="#ffb83a", es=0.35), root, segs=40, bevel=0.0)
    r6.export(os.path.join(OUT, f"{name}.glb"))
    print(f"lair: cage centre ({cx}, {cz}) r {R}; door arc +-50 deg towards +z")


# ------------------------------------------------------------------ Theo's house (street, day)
def house(name="house"):
    r6.reset()
    root = empty("p1v4_house")
    grass = M("grass", "#6fbf55", 0.95)
    B("Lawn", (80, 0.2, 14), (0, -0.1, -2), grass, root, bevel=0.0)
    B("Sidewalk", (80, 0.3, 4), (0, -0.05, 7), M("paving", "#d9cbb2", 0.85), root, bevel=0.0)
    for i in range(-20, 21):
        B(f"SwJoint{i}", (0.08, 0.02, 4), (i * 2.0, 0.105, 7), M("paving2", "#c4b394", 0.85), root, bevel=0.0)
    B("Curb", (80, 0.4, 0.6), (0, 0.0, 9.2), M("curb", "#a8a29a", 0.7), root, bevel=0.05)
    B("Street", (80, 0.2, 14), (0, -0.2, 16.5), M("asphalt", "#4a4d57", 0.9), root, bevel=0.0)
    for i in range(-8, 9):
        B(f"Dash{i}", (2.5, 0.02, 0.3), (i * 5.0, -0.09, 16.5), M("paint", "#f4f1e6", 0.6), root, bevel=0.0)
    B("FarSide", (80, 0.2, 14), (0, -0.1, 30.5), grass, root, bevel=0.0)
    B("Back", (90, 0.2, 60), (0, -0.12, -38), grass, root, bevel=0.0)
    # Theo's house: two storeys, gable roof, porch (floor y 1.5) with steps, door, windows
    body = M("house_teal", "#8cc7c2", 0.8)
    trim = M("trim_w", "#f4efe6", 0.6)
    roof = M("roof", "#c9574a", 0.7)
    B("HouseBody", (18, 14, 12), (0, 7, -15), body, root, bevel=0.1)
    for i in range(14):  # siding lines
        B(f"Siding{i}", (18.1, 0.08, 0.05), (0, 1.0 + i * 0.95, -8.97), M("siding", "#7ab4ae", 0.8), root, bevel=0.0)
    for sx in (-1, 1):  # gable roof (two slabs)
        B(f"Roof{sx}", (19.5, 0.6, 7.6), (0, 16.3, -15 + sx * 3.2), roof, root, bevel=0.1, rot=(sx * 35, 0, 0))
    B("RoofGable", (17.6, 4.0, 0.3), (0, 15.2, -9.05), body, root, bevel=0.0)
    B("Chimney", (1.8, 5, 1.8), (6, 18, -17), M("brick", "#a8553e", 0.8), root, bevel=0.08)
    # porch
    B("Porch", (12, 1.5, 4.5), (0, 0.75, -6.75), M("wood", "#b8875a", 0.7), root, bevel=0.06)
    for i in range(3):
        B(f"PorchStep{i}", (4.0, 0.5, 0.9), (0, 0.25 + i * 0.5, -3.6 - i * 0.9 + 0.9 * 0), M("wood", "#b8875a", 0.7), root, bevel=0.05)
    B("PorchStep0b", (4.0, 1.0, 0.9), (0, 0.5, -4.5 + 0.0), M("wood", "#b8875a", 0.7), root, bevel=0.05)
    B("PorchRoof", (13, 0.5, 5.2), (0, 7.4, -6.6), roof, root, bevel=0.1, rot=(8, 0, 0))
    for sx in (-1, 1):
        B(f"PorchPost{sx}", (0.5, 5.9, 0.5), (sx * 5.6, 4.45, -4.8), trim, root, bevel=0.08)
        for k in range(6):
            B(f"PorchBal{sx}{k}", (0.2, 1.4, 0.2), (sx * (2.8 + k * 0.5), 2.2, -4.8), trim, root, bevel=0.03)
        B(f"PorchRail{sx}", (3.2, 0.25, 0.3), (sx * 4.05, 3.0, -4.8), trim, root, bevel=0.04)
    B("Door", (2.6, 4.8, 0.3), (0, 3.9, -8.87), M("door_red", "#c9483e", 0.6), root, bevel=0.08)
    B("DoorFrame", (3.2, 5.4, 0.2), (0, 4.0, -8.92), trim, root, bevel=0.05)
    sphere("DoorKnob", 0.15, T(0.9, 3.8, -8.7), GOLD(), root, segs=8)
    B("Mat", (2.6, 0.05, 1.4), (0, 1.53, -7.6), M("mat", "#7a5a3a", 0.9), root, bevel=0.0)
    window_grid(root, "HW1", -8.5, -2.0, 2.4, 6.4, -9.0, 2, 1, "#f4efe6", lit_frac=0.0, seed=3)
    window_grid(root, "HW2", 2.0, 8.5, 2.4, 6.4, -9.0, 2, 1, "#f4efe6", lit_frac=0.0, seed=4)
    window_grid(root, "HW3", -8.5, 8.5, 9.0, 13.0, -9.0, 4, 1, "#f4efe6", lit_frac=0.0, seed=5)
    for sx in (-1, 1):  # shutters either side of each ground-floor window (centres +-3.625, +-6.875; frames 2.09 wide)
        for x in (sx * 3.625, sx * 6.875):
            for side in (-1, 1):
                B(f"Shutter{sx}{x}{side}", (0.5, 2.6, 0.15), (x + side * 1.33, 4.4, -8.85), M("shutter", "#3f6b8e", 0.6), root, bevel=0.04)
    # path, fence with a gate gap, mailbox, flower bed, trees
    B("Path", (3.0, 0.08, 9.5), (0, 0.04, 0.6), M("paving", "#d9cbb2", 0.85), root, bevel=0.0)
    pk = M("picket", "#ffffff", 0.6)
    for x in [x * 0.8 for x in range(-24, 25)]:
        if abs(x) < 2.0:
            continue
        B(f"Picket{x}", (0.35, 2.2, 0.15), (x, 1.1, 4.8), pk, root, bevel=0.05)
    for sx in (-1, 1):
        B(f"FenceRail{sx}", (17.4, 0.25, 0.1), (sx * 10.8, 1.5, 4.72), pk, root, bevel=0.03)
    C("MailPost", 0.15, 3.0, (3.2, 1.5, 5.6), M("wood", "#b8875a", 0.7), root, segs=8)
    B("Mailbox", (0.9, 0.9, 1.6), (3.2, 3.2, 5.6), M("mailbox", "#3f6b8e", 0.5, 0.3), root, bevel=0.25)
    for sx in (-1, 1):
        # flower beds start clear of the porch steps (they shared the steps' top face at x 1.5..2: flicker)
        B(f"Bed{sx}", (6.4, 0.5, 1.6), (sx * 5.3, 0.25, -3.2), M("soil", "#5a3e2a", 0.9), root, bevel=0.1)
        for i in range(9):
            c = ["#ff6b8a", "#ffd34d", "#ffffff"][i % 3]
            sphere(f"HFlower{sx}{i}", 0.25, T(sx * 5.3 - 2.8 + i * 0.7, 0.75, -3.2 + (0.4 if i % 2 else -0.4)), M("flower_" + c.lstrip("#"), c, 0.6), root, segs=8)
    tree(root, "YardTree", -13, -2, h=10, r=3.2)
    tree(root, "YardTree2", 14, 1, h=9, r=2.8, col="#4f9e3e")
    for k, x in enumerate((-12, 0, 12, 24, -24)):
        tree(root, f"StTree{k}", x + 6, 11.5, h=8, r=2.2, col="#5fae4a")
    # neighbours (left/right) + across the street
    cols = [("#f2d36b", "#3f6b8e"), ("#e8a8a0", "#5a7a4a"), ("#a8c8e8", "#8a4a3a"), ("#c9e0a0", "#6a4a8a")]
    for k, x in enumerate((-24, 24)):
        c, s = cols[k]
        B(f"NbBody{k}", (16, 12, 12), (x, 6, -16), M("nb_" + c.lstrip("#"), c, 0.8), root, bevel=0.1)
        for sx in (-1, 1):
            B(f"NbRoof{k}{sx}", (17.4, 0.6, 7), (x, 14.0, -16 + sx * 3.0), roof, root, bevel=0.1, rot=(sx * 32, 0, 0))
        B(f"NbGable{k}", (15.6, 3.6, 0.3), (x, 13.2, -10.05), M("nb_" + c.lstrip("#"), c, 0.8), root, bevel=0.0)
        window_grid(root, f"NbW{k}", x - 6.5, x + 6.5, 2.4, 10.6, -10.0, 3, 2, "#ffffff", lit_frac=0.0, seed=k + 7)
        B(f"NbDoor{k}", (2.4, 4.4, 0.3), (x + 4.5, 2.2, -9.9), M("nb_door_" + s.lstrip("#"), s, 0.6), root, bevel=0.06)
    for k, x in enumerate((-30, -10, 10, 30)):
        c, s = cols[(k + 2) % 4]
        B(f"AcBody{k}", (16, 11, 10), (x, 5.5, 44), M("nb_" + c.lstrip("#"), c, 0.8), root, bevel=0.1)
        for sx in (-1, 1):
            B(f"AcRoof{k}{sx}", (17.4, 0.6, 6), (x, 12.8, 44 + sx * 2.6), roof, root, bevel=0.1, rot=(sx * 32, 0, 0))
        window_grid(root, f"AcW{k}", x - 6, x + 6, 2.4, 9.6, 39.0, 3, 2, "#ffffff", lit_frac=0.0, seed=k + 11, face=-1)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ the diner (pancakes)
def diner(name="diner"):
    r6.reset()
    root = empty("p1v4_diner")
    B("Floor", (34, 0.3, 30), (0, -0.15, -3), M("dinerfloor", "#f4f1ea", 0.5), root, bevel=0.0)
    for i in range(-8, 9):
        for j in range(-9, 6):
            if (i + j) % 2 == 0:
                B(f"Chk{i}_{j}", (2.0, 0.03, 2.0), (i * 2.0 + 1, 0.01, j * 2.0 + 1), M("dinerchk", "#d8453a", 0.5), root, bevel=0.0)
    wall = M("dinerwall", "#9fd8d2", 0.8)
    B("Back", (34, 14, 0.6), (0, 7, -14.3), wall, root, bevel=0.0)
    B("BackStripe", (34, 0.8, 0.2), (0, 4.2, -13.95), M("dinerred", "#d8453a", 0.5), root, bevel=0.0)
    for sx in (-1, 1):
        B(f"Side{sx}", (0.6, 14, 30), (sx * 17.3, 7, -3), wall, root, bevel=0.0)
    # windows on the back wall: bright day outside (a sunny backdrop: sky panel + street)
    for k in range(3):
        x = -11 + k * 11
        B(f"Win{k}", (7.5, 5.0, 0.3), (x, 8.0, -14.0), M("dinerwin", "#cfe8ff", 0.2, emit="#dff0ff", es=0.9), root, bevel=0.0)
        B(f"WinF{k}", (8.1, 5.6, 0.2), (x, 8.0, -14.08), M("trim_w", "#f4efe6", 0.6), root, bevel=0.05)
        B(f"WinTree{k}", (2.0, 2.2, 0.1), (x + 2.0, 7.0, -13.83), M("wintree", "#7cc860", 0.8, emit="#7cc860", es=0.3), root, bevel=0.0)
    # booths along the back wall (red seats), tables
    red = M("dinerseat", "#d8453a", 0.45)
    chrome = M("chrome", "#e8ecf2", 0.2, 1.0)
    for k in range(3):
        x = -11 + k * 11
        for dz in (-12.6, -8.4):
            B(f"BoothSeat{k}{dz}", (6.0, 1.0, 2.0), (x, 1.9, dz), red, root, bevel=0.2)
            B(f"BoothBack{k}{dz}", (6.0, 3.0, 0.8), (x, 3.5, dz + (-0.8 if dz < -10 else 0.8)), red, root, bevel=0.25)
            B(f"BoothBase{k}{dz}", (5.6, 1.4, 1.8), (x, 0.7, dz), M("boothbase", "#8a2a24", 0.6), root, bevel=0.06)
        B(f"Table{k}", (5.0, 0.3, 2.4), (x, 3.0, -10.5), M("tabletop", "#f4f1ea", 0.4), root, bevel=0.06)
        C(f"TableLeg{k}", 0.2, 2.9, (x, 1.45, -10.5), chrome, root, segs=10)
    # counter between the kids (stools behind it, z ~ -1) and the camera; pie case, napkins, syrup
    B("Counter", (18, 3.2, 2.4), (0, 1.6, 2.2), M("counterfront", "#d8453a", 0.5), root, bevel=0.08)
    B("CounterTop", (18.6, 0.3, 3.0), (0, 3.35, 2.0), M("countertop", "#f4f1ea", 0.3), root, bevel=0.06)
    B("CounterTrim", (18.2, 0.25, 0.1), (0, 2.6, 3.42), chrome, root, bevel=0.0)
    for k in range(6):
        x = -7.5 + k * 3.0
        C(f"StoolPost{k}", 0.2, 2.8, (x, 1.4, -0.6), chrome, root, segs=10)
        C(f"StoolSeat{k}", 0.9, 0.45, (x, 2.95, -0.6), red, root, segs=16)
        C(f"StoolFoot{k}", 0.7, 0.15, (x, 0.08, -0.6), chrome, root, segs=16)
    # props on the counter: pancake stacks (at the two middle stools), syrup, cups, a napkin box
    plate = M("plate", "#ffffff", 0.3)
    cake = M("pancake", "#e0a050", 0.6)
    butter = M("butter", "#ffe98a", 0.4)
    syrup = M("syrup", "#9c4a1a", 0.2)
    for k, x in enumerate((-1.5, 1.5)):
        C(f"Plate{k}", 0.8, 0.1, (x, 3.55, 1.2), plate, root, segs=24)
        for i in range(3):
            C(f"Pancake{k}_{i}", 0.58 - i * 0.02, 0.16, (x, 3.68 + i * 0.16, 1.2), cake, root, segs=20, bevel=0.06)
        C(f"Syrup{k}", 0.45, 0.05, (x, 4.04, 1.2), syrup, root, segs=16, bevel=0.0)
        B(f"Butter{k}", (0.3, 0.16, 0.3), (x, 4.12, 1.2), butter, root, bevel=0.04)
        C(f"Cup{k}", 0.26, 0.55, (x + 1.1, 3.78, 1.6), M("cup", "#9fd8d2", 0.4), root, segs=12)
    C("SyrupBottle", 0.22, 0.8, (0, 3.9, 2.2), M("syrupbottle", "#c87a3a", 0.2, 0.0), root, segs=12)
    C("SyrupCap", 0.16, 0.22, (0, 4.4, 2.2), M("dinerred", "#d8453a", 0.5), root, segs=12)
    B("Napkins", (0.8, 0.8, 0.6), (4.0, 3.9, 1.8), chrome, root, bevel=0.08)
    C("PieCase", 1.4, 1.8, (-6.0, 4.4, 1.8), M("pieglass", "#dff0ff", 0.1, 0.2), root, segs=16)
    C("Pie", 1.0, 0.5, (-6.0, 3.85, 1.8), M("pie", "#d88a4a", 0.6), root, segs=16)
    # pendant lamps + a picture menu board (pancakes / cup shapes, no text) + a jukebox
    for k in range(4):
        x = -9 + k * 6
        C(f"PendCord{k}", 0.05, 4.0, (x, 12.0, -1.0), M("iron", "#2f3640", 0.5, 0.5), root, segs=6, bevel=0.0)
        C(f"PendShade{k}", 1.0, 0.9, (x, 9.6, -1.0), M("dinerred", "#d8453a", 0.5), root, segs=16, r2=0.3)
        sphere(f"PendBulb{k}", 0.35, T(x, 9.1, -1.0), M("bulb", "#fff1c9", 0.3, emit="#ffd98a", es=3.0), root, segs=10)
    B("MenuBoard", (8, 3.0, 0.2), (0, 11.5, -13.9), M("board_dark", "#2a2e36", 0.6), root, bevel=0.06)
    for i in range(3):
        C(f"MenuPic{i}", 0.6, 0.12, (-2.5 + i * 2.5, 11.5, -13.75), M("pancake", "#e0a050", 0.6), root, segs=16).rotation_euler = (math.radians(90), 0, 0)
    B("Jukebox", (3.0, 5.0, 2.0), (14.5, 2.5, -12.5), M("jukebox", "#e8b84a", 0.4, 0.4), root, bevel=0.5)
    B("JukeGlow", (2.2, 2.4, 0.1), (14.5, 3.2, -11.45), M("jukeglow", "#ff9ad5", 0.3, emit="#ff7ac0", es=1.0), root, bevel=0.0)
    r6.export(os.path.join(OUT, f"{name}.glb"))


# ------------------------------------------------------------------ hand / story props (origin at the grip)
def props(only=None):
    import castlib
    from r6 import box as rbox, cyl as rcyl, sphere as rsph, star as rstar

    def walkie(root, col):
        body = castlib.fixed("walkie_" + col.lstrip("#"), col, 0.45)
        rbox("WalkieBody", (0.55, 0.32, 1.0), (0, -0.55, 0.25), body, root, bevel=0.08)
        rbox("WalkieGrille", (0.42, 0.05, 0.42), (0, -0.72, 0.2), castlib.fixed("grille", "#2a2e36", 0.6), root, bevel=0.02)
        rcyl("WalkieAntenna", 0.06, 0.8, (0.16, -0.55, 1.1), castlib.fixed("antenna", "#1b1c22", 0.5), root, segs=8, bevel=0.0)
        rsph("WalkieLed", 0.06, (-0.15, -0.72, 0.62), castlib.fixed("led", "#ff4a3a", 0.3, emit="#ff4a3a", es=4.0), root, segs=8)
        rbox("WalkieKnob", (0.12, 0.12, 0.12), (-0.15, -0.55, 0.82), castlib.fixed("grille", "#2a2e36", 0.6), root, bevel=0.03)

    def feather(root, col, gold=False):
        m = castlib.fixed("feather_" + col.lstrip("#"), col, 0.4 if gold else 0.8, 1.0 if gold else 0.0)
        rcyl("FeatherQuill", 0.035, 1.5, (0, -0.55, 0.55), castlib.fixed("quill", "#f2efe6" if not gold else "#f0bd45", 0.5, 1.0 if gold else 0.0), root, segs=6, bevel=0.0)
        for i in range(7):  # vane: overlapping tapered leaves either side of the quill
            z = 0.35 + i * 0.16
            for sx in (-1, 1):
                rbox(f"Vane{i}{sx}", (0.32 - abs(i - 3) * 0.04, 0.03, 0.22), (sx * 0.15, -0.55, z), m, root, bevel=0.01, rot=(0, sx * -30, 0))
        if gold:  # the tiny star stamped on it
            rstar("FeatherStar", 0.12, 0.05, 0.04, (0.0, -0.585, 0.85), castlib.fixed("stampstar", "#fff6dc", 0.3, emit="#fff2c0", es=2.0), root)
        else:  # gray paint flaking off: a sliver of gold shows
            rbox("FeatherChip", (0.1, 0.035, 0.12), (0.12, -0.556, 0.75), castlib.fixed("feather_f0bd45", "#f0bd45", 0.4, 1.0), root, bevel=0.0)

    def hatch_lid(root):
        """Hinged at its back edge (origin); the lid lies flat towards +Three z (Blender -Y). 2.8 x 2.8, gold star on top."""
        rbox("HatchLid", (2.8, 2.8, 0.22), (0, -1.4, 0.11), castlib.fixed("hatchmetal", "#8a8f98", 0.4, 0.8), root, bevel=0.06)
        rbox("HatchBolt", (2.4, 2.4, 0.05), (0, -1.4, 0.24), castlib.fixed("hatchtop", "#9aa0aa", 0.35, 0.8), root, bevel=0.02)
        rstar("HatchStar", 0.85, 0.36, 0.12, (0, -1.4, 0.3), castlib.fixed("hatchstar", "#f0bd45", 0.28, 1.0), root, rot=(0, 0, 0))
        rbox("HatchHandle", (0.8, 0.14, 0.14), (0, -2.55, 0.36), castlib.fixed("hatchtop", "#9aa0aa", 0.35, 0.8), root, bevel=0.04)

    def cage_door(root):
        """Front arc (+-50 deg) of the lair cage bars as one piece; origin = cage centre on the floor (r 4.6)."""
        bar = castlib.fixed("cagebar", "#fff1c0", 0.3, 0.3, emit="#ffd25a", es=1.8)
        R = 4.6
        for i in range(-3, 4):
            a = math.radians(i * (100 / 7))
            rcyl(f"DoorBar{i}", 0.12, 8.6, (math.sin(a) * R, -math.cos(a) * R, 4.85), bar, root, segs=8, bevel=0.0)
        for z in (2.2, 4.8, 7.4):
            for i in range(-3, 3):
                a0, a1 = math.radians(i * (100 / 7)), math.radians((i + 1) * (100 / 7))
                am = (a0 + a1) / 2
                rbox(f"DoorRail{z}{i}", (2 * R * math.sin((a1 - a0) / 2), 0.16, 0.16), (math.sin(am) * R, -math.cos(am) * R, z), bar, root,
                     bevel=0.03, rot=(0, 0, math.degrees(am)))

    def news_mic(root):
        rcyl("MicHandle", 0.1, 0.9, (0, -0.5, 0.2), castlib.fixed("mic", "#1b1c22", 0.5), root, segs=10, bevel=0.0)
        rsph("MicHead", 0.22, (0, -0.5, 0.75), castlib.fixed("micgrille", "#8a8f98", 0.4, 0.6), root, segs=12)

    items = {"walkie": lambda r: walkie(r, "#ff8a1e"), "walkie_blue": lambda r: walkie(r, "#3f8fd8"),
             "feather_gray": lambda r: feather(r, "#9aa0aa"), "feather_gold": lambda r: feather(r, "#f0bd45", gold=True),
             "hatch_lid": hatch_lid, "cage_door": cage_door, "news_mic": news_mic}
    for nm, fn in items.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = empty(nm)
        fn(root)
        r6.export(os.path.join(PROPS_OUT, f"{nm}.glb"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    want = lambda k: not only or k in only  # noqa: E731
    if want("props"):
        props()
    if want("square"):
        square()
    if want("lair"):
        lair()
    if want("room_kai"):
        room("room_kai", "#7fa8d8", "#5f88b8", "#b8875a", "#3f6fd8", "#ff8a1e", seed=3)
    if want("room_theo"):
        room("room_theo", "#9fd09a", "#7fb07a", "#c49a6a", "#2fa36b", "#24346e", seed=8, theo=True)
    if want("house"):
        house()
    if want("diner"):
        diner()
    for f in sorted(os.listdir(OUT)):
        print(f"{f:20s} {os.path.getsize(os.path.join(OUT, f)) / 1e6:.2f} MB")
