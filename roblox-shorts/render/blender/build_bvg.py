"""Boys vs Girls battle Shorts (shots/bvg_*): the neon arena, the battle props and the two hero outfits.

    bpyenv/bin/python blender/build_bvg.py [-- names]     -> assets/bvg/<name>.glb, assets/cast/bvg/<hero>.glb

Set + props (Blender Z up, front -Y = Three.js +Z):
  arena       neon battle arena: floor split blue (x<0) / pink (x>0) with neon lines, light-bulb walls (blue left, pink
              right), a white neon divider, slanted neon bars, dark ceiling. Bulbs are joined per material.
  vs_sign     "BOYS | GIRLS" header (real font: Inter Black), big gold "VS", two glass meter tubes on a dark back panel
  fill_b/p    the glowing meter liquid (a 10-stud column; the shot slides it up out of the floor)
  screen_g/b  big video screens (9:16, glowing picture of each hero: the picture is rendered first, see make_bvg.py)
  shard_b/p   one flying piece of a shattered screen (dark back, glowing face)
  rope        tug-of-war rope with a red marker flag in the middle (origin at the flag)
  btn_desk    the button desk: white top, dark front with a blue LIKE plate and a red SUBSCRIBE plate (Inter Black)
  btn_like    blue push button cap / btn_sub  red push button cap
  obby        floating obby blocks over the void (the boys' jab)
  gamer_desk  gamer desk + monitor + keyboard (flipped in rage)
  hallway     dark spooky hallway (doors, wainscot, a hanging lamp) for the girls' jab
  monster     a goofy blocky purple monster with googly eyes (kid-safe jump scare)
Heroes (castlib_v2 R6 rig, every pose / face works): bvg_mia (holographic jacket, giant bow), bvg_kai (lightning
jacket, blue cap). Wear blocks -> assets/cast/bvg/wear.json. No logos, no brands, no studs, no headphones.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "cast"))
import bpy  # noqa: E402
import r6  # noqa: E402
from r6 import box, cyl, empty, mat, sculpt, sphere, star, tri  # noqa: E402

OUT = os.path.join(ROOT, "assets", "bvg")
OUT_CAST = os.path.join(ROOT, "assets", "cast", "bvg")
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
PIC = os.environ.get("BVG_PIC", "/tmp/claude-0/s/300375406314/scratchpad/bvg/pic")  # screen pictures (make_bvg.py --pics)
BLUE, PINK = "#2f6bff", "#ff4fae"


def M(name, col, rough=0.5, metal=0.0, emit=None, es=1.0):
    return mat("bvg_" + name, col, rough, metal, emit, es)


def glow(name, col, es=2.5):
    return mat("bvg_" + name + "glow", col, 0.4, 0.0, col, es)


def join_by_material(root):
    groups = {}
    for ob in root.children_recursive:
        if ob.type == "MESH" and ob.data.materials and not ob.modifiers:
            groups.setdefault(ob.data.materials[0].name, []).append(ob)
    for name, obs in groups.items():
        if len(obs) < 2:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for ob in obs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
        obs[0].name = "J_" + name


def text(name, body, size, center, material, parent, depth=0.12, rot=(90, 0, 0)):
    """Real-font text (Inter Black) as a mesh, centred on `center`, facing -Y by default."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.extrude = depth / 2
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(material)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.view_layer.objects.active
    ob.location = center
    ob.rotation_euler = [math.radians(a) for a in rot]
    r6._parent_keep(ob, parent)
    return ob


def picture(name, img_path, w, h, center, parent, es=0.8):
    """A glowing picture plane (w x h) facing -Y; the image is packed into the GLB (base colour + emission)."""
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    ob.rotation_euler = (math.radians(90), 0, 0)
    ob.location = center
    m = bpy.data.materials.new("bvg_vid" + name.lower() + "glow")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    if os.path.exists(img_path):
        tx = m.node_tree.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(img_path)
        tx.image.pack()
        m.node_tree.links.new(tx.outputs["Color"], p.inputs["Base Color"])
        m.node_tree.links.new(tx.outputs["Color"], p.inputs["Emission Color"])
    else:
        print("WARNING: no picture", img_path)
        p.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1)
    p.inputs["Emission Strength"].default_value = es
    p.inputs["Roughness"].default_value = 0.3
    ob.data.materials.append(m)
    r6._parent_keep(ob, parent)
    return ob


# ------------------------------------------------------------------ the arena
def bulbs(root, mat_, x0, x1, z0, z1, y, step=1.1, axis="Y", band=3, gap=1):
    """A wall of little light bulbs in vertical bands (`band` columns, then `gap` empty columns)."""
    n = int((x1 - x0) / step)
    for i in range(n):
        if i % (band + gap) >= band:
            continue
        u = x0 + (i + 0.5) * step
        for j in range(int((z1 - z0) / step)):
            z = z0 + (j + 0.5) * step
            if axis == "Y":
                cyl(f"B{u:.1f}_{z:.1f}", 0.17, 0.16, (u, y, z), mat_, root, axis="Y", segs=8, bevel=0.0)
            else:
                cyl(f"B{u:.1f}_{z:.1f}", 0.17, 0.16, (y, u, z), mat_, root, axis="X", segs=8, bevel=0.0)


def arena(root):
    W, BACK, FRONT, TOP = 18.0, 14.5, -34.0, 26.0
    sb, sp = M("stage_blue", "#16257a", 0.22), M("stage_pink", "#8a1a5e", 0.22)
    box("StageL", (W, BACK - FRONT, 0.6), (-W / 2, (BACK + FRONT) / 2, -0.3), sb, root, bevel=0.0)
    box("StageR", (W, BACK - FRONT, 0.6), (W / 2, (BACK + FRONT) / 2, -0.3), sp, root, bevel=0.0)
    nb, npk, nw = glow("neon_b", "#4aa8ff", 3.0), glow("neon_p", "#ff5cc0", 3.0), glow("neon_w", "#f4f0ff", 3.0)
    box("FloorMid", (0.22, BACK - FRONT, 0.04), (0, (BACK + FRONT) / 2, 0.01), nw, root, bevel=0.0)
    for x in (6, 12):
        box(f"FloorLineL{x}", (0.14, BACK - FRONT, 0.03), (-x, (BACK + FRONT) / 2, 0.01), nb, root, bevel=0.0)
        box(f"FloorLineR{x}", (0.14, BACK - FRONT, 0.03), (x, (BACK + FRONT) / 2, 0.01), npk, root, bevel=0.0)
    for y in (6.0, -2.0, -12.0):
        box(f"FloorCrossL{y}", (W, 0.12, 0.03), (-W / 2, y, 0.01), nb, root, bevel=0.0)
        box(f"FloorCrossR{y}", (W, 0.12, 0.03), (W / 2, y, 0.01), npk, root, bevel=0.0)
    pb = M("panel_blue", "#2448d8", 0.45, 0.0, "#2448d8", 0.35)
    pp = M("panel_pink", "#e8449a", 0.45, 0.0, "#e8449a", 0.35)
    box("BackL", (W, 0.4, TOP), (-W / 2, BACK + 0.2, TOP / 2), pb, root, bevel=0.0)
    box("BackR", (W, 0.4, TOP), (W / 2, BACK + 0.2, TOP / 2), pp, root, bevel=0.0)
    box("SideL", (0.4, BACK - FRONT, TOP), (-W - 0.2, (BACK + FRONT) / 2, TOP / 2), pb, root, bevel=0.0)
    box("SideR", (0.4, BACK - FRONT, TOP), (W + 0.2, (BACK + FRONT) / 2, TOP / 2), pp, root, bevel=0.0)
    box("FrontL", (W, 0.4, TOP), (-W / 2, FRONT - 0.2, TOP / 2), pb, root, bevel=0.0)
    box("FrontR", (W, 0.4, TOP), (W / 2, FRONT - 0.2, TOP / 2), pp, root, bevel=0.0)
    box("Ceil", (2 * W + 1, BACK - FRONT, 0.4), (0, (BACK + FRONT) / 2, TOP + 0.2), M("ceil_dark", "#120f2c", 0.7), root, bevel=0.0)
    bb, bpk = glow("bulb_b", "#d8ecff", 4.0), glow("bulb_p", "#ffe0f0", 4.0)
    bulbs(root, bb, -W, -0.6, 0.6, TOP - 0.4, BACK - 0.04)
    bulbs(root, bpk, 0.6, W, 0.6, TOP - 0.4, BACK - 0.04)
    bulbs(root, bb, FRONT + 1, BACK - 1, 0.6, TOP - 0.4, -W + 0.04, axis="X")
    bulbs(root, bpk, FRONT + 1, BACK - 1, 0.6, TOP - 0.4, W - 0.04, axis="X")
    # neon bands between the bulb columns + the white divider
    for x in [-W + 4.4 * k + 3.3 for k in range(4)]:
        box(f"BandL{x:.1f}", (0.12, 0.1, TOP - 1), (x, BACK - 0.1, TOP / 2), nb, root, bevel=0.0)
        box(f"BandR{x:.1f}", (0.12, 0.1, TOP - 1), (-x, BACK - 0.1, TOP / 2), npk, root, bevel=0.0)
    box("Divider", (0.5, 0.3, TOP), (0, BACK - 0.1, TOP / 2), nw, root, bevel=0.0)
    for k, y in enumerate((-30, -22, -14, -6, 2, 10)):  # slanted neon bars on the side walls
        box(f"SlantL{k}", (0.12, 0.18, 9), (-W + 0.12, y, 15), nw, root, bevel=0.0, rot=(32, 0, 0))
        box(f"SlantR{k}", (0.12, 0.18, 9), (W - 0.12, y, 15), nw, root, bevel=0.0, rot=(-32, 0, 0))
    for k, x in enumerate((-14, -7, 7, 14)):  # ceiling strips
        box(f"CeilStrip{k}", (0.3, BACK - FRONT, 0.06), (x, (BACK + FRONT) / 2, TOP - 0.05), nb if x < 0 else npk, root, bevel=0.0)
    join_by_material(root)


# ------------------------------------------------------------------ VS sign + meters
def vs_sign(root):
    back = M("signback", "#17142e", 0.5)
    box("SignBack", (11.5, 0.4, 13.4), (0, 0.6, 6.7), back, root, bevel=0.15)
    edge = glow("neon_w", "#f4f0ff", 3.0)
    for sx in (-1, 1):
        box(f"SignEdge{sx}", (0.16, 0.1, 13.4), (sx * 5.8, 0.38, 6.7), edge, root, bevel=0.0)
    box("SignEdgeTop", (11.7, 0.1, 0.16), (0, 0.38, 13.4), edge, root, bevel=0.0)
    white = glow("txtwhite", "#ffffff", 1.6)
    for sx, col, word in ((-1, "#3d6bff", "BOYS"), (1, "#ff5fae", "GIRLS")):
        box(f"Head{word}", (5.0, 0.6, 2.0), (sx * 2.8, -0.2, 15.0), M("signhead_" + word.lower(), col, 0.35), root, bevel=0.25)
        text(f"Txt{word}", word, 1.15, (sx * 2.8, -0.56, 15.0), white, root, depth=0.14)
    gold = mat("bvg_vsgoldglow", "#ffc23a", 0.3, 0.5, "#ffb21a", 2.2)
    text("TxtVS", "VS", 3.4, (0, -1.0, 6.4), gold, root, depth=0.6)
    gl = M("tubedark", "#1a1838", 0.12)
    hl = glow("tubeshine", "#ffffff", 1.2)
    met = M("tubemetal", "#c9ccd8", 0.25, 0.9)
    for sx in (-1, 1):
        x = sx * 3.9
        cyl(f"Tube{sx}", 1.0, 11.0, (x, -1.2, 5.5), gl, root, segs=32, bevel=0.0)
        box(f"TubeShine{sx}", (0.08, 0.04, 9.6), (x - 0.62, -2.28, 5.6), hl, root, bevel=0.0)
        cyl(f"TubeCapTop{sx}", 1.22, 0.4, (x, -1.2, 11.1), met, root, segs=32, bevel=0.06)
        cyl(f"TubeCapBot{sx}", 1.22, 0.3, (x, -1.2, 0.15), met, root, segs=32, bevel=0.06)
        for k in range(1, 10):
            box(f"Tick{sx}_{k}", (0.5 if k % 3 else 0.8, 0.06, 0.08), (x - sx * 1.5, -0.9, 1.1 * k), edge, root, bevel=0.0)
    join_by_material(root)


def fill(root, col):
    cyl("Fill", 1.06, 10.6, (0, 0, -5.3), glow("fill" + col.lstrip("#"), col, 3.0), root, segs=32, bevel=0.0)
    cyl("FillTop", 1.08, 0.12, (0, 0, -0.06), glow("filltop", "#ffffff", 3.0), root, segs=32, bevel=0.0)


def screen(root, who):
    col = PINK if who == "g" else BLUE
    bez = M("bezel", "#15151c", 0.35, 0.3)
    box("Bezel", (6.6, 0.5, 11.4), (0, 0.15, 5.7), bez, root, bevel=0.2)
    rim = glow("neon_p" if who == "g" else "neon_b", col, 3.0)
    for sx in (-1, 1):
        box(f"Rim{sx}", (0.1, 0.1, 11.0), (sx * 3.32, -0.12, 5.7), rim, root, bevel=0.0)
    for sz in (0.2, 11.2):
        box(f"RimH{sz}", (6.7, 0.1, 0.1), (0, -0.12, sz), rim, root, bevel=0.0)
    picture("Pic" + who, os.path.join(PIC, f"screen_{who}.png"), 6.0, 10.67, (0, -0.12, 5.7), root)
    box("Stand", (0.5, 0.5, 2.0), (0, 0.5, -1.0), bez, root, bevel=0.1)
    box("Foot", (3.0, 1.6, 0.25), (0, 0.5, -1.9), bez, root, bevel=0.08)


def shard(root, col):
    box("ShardBack", (1.0, 0.18, 0.8), (0, 0.06, 0), M("shardback", "#121218", 0.4), root, bevel=0.03, rot=(0, 18, 0))
    box("ShardFace", (0.9, 0.04, 0.7), (0, -0.05, 0), glow("shard" + col.lstrip("#"), col, 2.4), root, bevel=0.0, rot=(0, 18, 0))


def rope(root):
    rp = M("rope", "#d8b47a", 0.9)
    cyl("Rope", 0.13, 5.0, (0, 0, 0), rp, root, axis="X", segs=10, bevel=0.0)
    for k in range(-4, 5):
        cyl(f"Twist{k}", 0.15, 0.08, (k * 0.5, 0, 0), M("ropedark", "#a8834e", 0.9), root, axis="X", segs=10, bevel=0.0)
    tri("Flag", 0.7, 1.0, 0.04, (0, 0, -0.05), M("flagred", "#ff2a3a", 0.6), root)


def btn_desk(root):
    top, front = M("desktop", "#f2f2f6", 0.35), M("deskfront", "#1a1830", 0.45)
    box("DeskTop", (9.0, 3.2, 0.4), (0, 0, 3.6), top, root, bevel=0.12)
    box("DeskBody", (8.8, 3.0, 3.4), (0, 0.05, 1.7), front, root, bevel=0.1)
    edge = glow("neon_w", "#f4f0ff", 3.0)
    box("DeskEdge", (9.0, 0.08, 0.08), (0, -1.62, 3.4), edge, root, bevel=0.0)
    white = glow("txtwhite", "#ffffff", 1.6)
    for sx, col, word, sz in ((-1, "#2f7bff", "LIKE", 0.8), (1, "#ff2a3a", "SUBSCRIBE", 0.52)):
        box(f"Plate{word}", (3.9, 0.2, 1.3), (sx * 2.2, -1.6, 2.3), M("plate_" + word.lower(), col, 0.3), root, bevel=0.15)
        text(f"Txt{word}", word, sz, (sx * 2.2, -1.74, 2.3), white, root, depth=0.08)
        cyl(f"BtnBase{sx}", 1.45, 0.35, (sx * 2.2, 0, 3.95), M("btnbase", "#2a2a33", 0.3, 0.6), root, segs=36, bevel=0.06)
    join_by_material(root)


def btn_cap(root, col):
    cyl("Cap", 1.2, 0.6, (0, 0, 0.3), M("btn" + col.lstrip("#"), col, 0.18), root, segs=36, bevel=0.15)
    cyl("CapShine", 0.6, 0.04, (-0.25, 0.25, 0.61), glow("btnshine", "#ffffff", 0.6), root, segs=24, bevel=0.0)


def obby(root):
    cols = ["#ff4b4b", "#ffb020", "#3fd06a", "#36a8ff", "#b46bff"]
    # (x, y, z, w) block tops at z: a course running left -> right across the frame (Three x)
    course = [(-12, 0, 0.0, 4.0), (-6.5, 0, 0.6, 2.4), (-2.5, 0, 1.2, 2.2), (2.6, 0, 1.2, 1.6), (7.0, 0, 1.9, 2.6), (12, 0, 2.6, 3.0)]
    for k, (x, y, z, w) in enumerate(course):
        box(f"Block{k}", (w, w, 1.2), (x, y, z - 0.6), M(f"obby{k}", cols[k % 5], 0.35), root, bevel=0.12)
    for k in range(14):  # far floating blocks in the void
        a = k * 2.399
        x, y, z = 22 * math.cos(a), 18 + 14 * math.sin(a) ** 2 + k, -4 + (k * 7) % 11
        box(f"FarBlock{k}", (2, 2, 0.8), (x, y, z), M(f"obby{k % 5}", cols[k % 5], 0.35), root, bevel=0.1)
    for k, (x, z) in enumerate([(-8, 6), (4, 8), (14, 5)]):  # spinning-kill neon bars look (static)
        box(f"Kill{k}", (0.3, 0.3, 0.3), (x, 4, z), glow("killred", "#ff3040", 2.0), root, bevel=0.05)


def gamer_desk(root):
    wood, leg = M("gdesk", "#2a2a3a", 0.4), M("gdeskleg", "#15151c", 0.3, 0.6)
    box("Top", (5.2, 2.4, 0.25), (0, 0, 2.6), wood, root, bevel=0.08)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"Leg{sx}{sy}", (0.25, 0.25, 2.5), (sx * 2.35, sy * 1.0, 1.25), leg, root, bevel=0.04)
    box("MonStand", (0.3, 0.3, 0.7), (-1.3, 0.6, 3.0), leg, root, bevel=0.05)
    box("Monitor", (2.6, 0.25, 1.6), (-1.3, 0.55, 4.05), M("monitor", "#101016", 0.3), root, bevel=0.08)
    box("MonGlow", (2.35, 0.05, 1.35), (-1.3, 0.41, 4.05), glow("mon", "#36a8ff", 2.0), root, bevel=0.0)
    box("Keyboard", (2.2, 0.7, 0.12), (0.8, -0.4, 2.78), M("keys", "#1d1d26", 0.4), root, bevel=0.04)
    box("KeyGlow", (2.0, 0.55, 0.03), (0.8, -0.4, 2.85), glow("keys", "#7a5cff", 1.5), root, bevel=0.0)
    box("Mouse", (0.3, 0.45, 0.14), (1.6, -0.4, 2.8), M("mouse", "#1d1d26", 0.4), root, bevel=0.06)
    box("Can", (0.3, 0.3, 0.5), (-1.9, -0.3, 2.98), M("can", "#36d07a", 0.3, 0.4), root, bevel=0.06)


def hallway(root):
    L, Wd, Ht = 40.0, 7.0, 9.0
    box("Floor", (Wd, L, 0.4), (0, L / 2 - 6, -0.2), M("hallcarpet", "#3a2430", 0.9), root, bevel=0.0)
    box("Ceil", (Wd, L, 0.4), (0, L / 2 - 6, Ht), M("hallceiling", "#24222c", 0.9), root, bevel=0.0)
    box("End", (Wd, 0.4, Ht), (0, L - 6, Ht / 2), M("hallwall", "#2c3a36", 0.9), root, bevel=0.0)
    for sx in (-1, 1):
        box(f"Wall{sx}", (0.4, L, Ht), (sx * Wd / 2, L / 2 - 6, Ht / 2), M("hallwall", "#2c3a36", 0.9), root, bevel=0.0)
        box(f"Wains{sx}", (0.2, L, 2.6), (sx * (Wd / 2 - 0.25), L / 2 - 6, 1.3), M("hallwainscot", "#3a2a22", 0.8), root, bevel=0.0)
        for k, y in enumerate((2.0, 10.0, 18.0, 26.0)):
            box(f"Door{sx}_{k}", (0.3, 2.6, 5.4), (sx * (Wd / 2 - 0.3), y, 2.7), M("halldoor", "#4a2e22", 0.7), root, bevel=0.06)
            sphere(f"Knob{sx}_{k}", 0.12, (sx * (Wd / 2 - 0.5), y - 0.9, 2.6), M("knobgold", "#c9a24a", 0.3, 0.8), root, segs=10)
            box(f"Frame{sx}_{k}", (0.32, 3.0, 0.3), (sx * (Wd / 2 - 0.28), y, 5.5), M("hallframe", "#2a1a14", 0.7), root, bevel=0.03)
    for k, y in enumerate((4.0, 16.0)):
        cyl(f"LampCord{k}", 0.04, 1.4, (0, y, Ht - 0.7), M("cord", "#111111", 0.8), root, segs=6, bevel=0.0)
        sphere(f"LampBulb{k}", 0.32, (0, y, Ht - 1.6), glow("hallbulb", "#ffcf7a", 2.5), root, segs=12)
    join_by_material(root)


def monster(root):
    fur, dark = M("monsterfur", "#7a3cff", 0.85), M("monsterdark", "#4a1fb0", 0.85)
    box("Body", (2.6, 2.0, 2.8), (0, 0, 2.2), fur, root, bevel=0.5)
    box("Belly", (1.6, 0.1, 1.6), (0, -1.02, 1.9), M("monsterbelly", "#b58cff", 0.85), root, bevel=0.3)
    box("Head", (3.0, 2.4, 2.2), (0, -0.1, 4.6), fur, root, bevel=0.6)
    for sx in (-1, 1):
        sphere(f"Eye{sx}", 0.6, (sx * 0.72, -1.25, 5.0), M("eyewhite", "#ffffff", 0.2), root, segs=16)
        sphere(f"Pupil{sx}", 0.24, (sx * 0.62 + 0.12, -1.8, 4.86 + 0.1 * sx), M("pupil", "#111111", 0.2), root, segs=12)
        cyl(f"Horn{sx}", 0.22, 0.9, (sx * 1.1, 0, 6.0), M("horn", "#ffd36a", 0.4), root, segs=10, bevel=0.0, radius2=0.04, rot=(0, sx * 20, 0))
        box(f"Arm{sx}", (0.6, 0.6, 1.8), (sx * 1.7, -0.4, 3.6), dark, root, bevel=0.25, rot=(30, sx * -35, 0))
        box(f"Leg{sx}", (0.9, 0.9, 1.0), (sx * 0.7, 0, 0.5), dark, root, bevel=0.3)
    box("Mouth", (1.6, 0.1, 0.6), (0, -1.33, 4.0), M("mouthdark", "#2a0a3a", 0.6), root, bevel=0.2)
    for k in range(3):
        box(f"Tooth{k}", (0.24, 0.08, 0.26), (-0.45 + 0.45 * k, -1.39, 4.2), M("eyewhite", "#ffffff", 0.2), root, bevel=0.04)
    box("Tongue", (0.5, 0.06, 0.25), (0.2, -1.4, 3.85), M("tongue", "#ff6aa8", 0.5), root, bevel=0.08)


ITEMS = {"arena": arena, "vs_sign": vs_sign, "fill_b": lambda r: fill(r, "#3f86ff"), "fill_p": lambda r: fill(r, "#ff4fae"),
         "screen_g": lambda r: screen(r, "g"), "screen_b": lambda r: screen(r, "b"),
         "shard_b": lambda r: shard(r, "#3f86ff"), "shard_p": lambda r: shard(r, "#ff4fae"), "rope": rope, "btn_desk": btn_desk,
         "btn_like": lambda r: btn_cap(r, "#2f7bff"), "btn_sub": lambda r: btn_cap(r, "#ff2a3a"), "obby": obby,
         "gamer_desk": gamer_desk, "hallway": hallway, "monster": monster}


# ------------------------------------------------------------------ the two heroes (cast v2 rig)
def heroes():
    import castlib_v2
    from castlib import fixed, HZ

    def a_big_bow(P, a):
        """Giant hair bow on her left side above the ear (two puffy loops, a knot, two tails)."""
        h = P["head"]
        c = fixed("bowfabric", a["color"], 0.45)
        k = fixed("bowknot", a.get("knot", a["color"]), 0.45)
        sx = a.get("side", 1)
        cx, cy, cz = sx * 0.52, -0.3, HZ + 0.82
        tilt = sx * -24
        for s in (-1, 1):
            sculpt(f"BowLoop{s}", [("ball", (0.82, 0.34, 0.62), (cx + s * 0.44, cy, cz + 0.05 * s), (0, tilt + s * 14, 0))], c, h,
                   voxel=0.03, smooth=6, decimate=0.6)
            box(f"BowTail{s}", (0.2, 0.08, 0.55), (cx + s * 0.2, cy - 0.04, cz - 0.42), c, h, bevel=0.04, rot=(0, tilt + s * 22, 0))
        sphere("BowKnot", 0.2, (cx, cy - 0.12, cz), k, h, scale=(1, 0.8, 1.1), segs=12)

    def a_sequins(P, a):
        """Holographic jacket: diagonal iridescent bands on the front panels + glowing star sequins."""
        t = P["torso"]
        cols = a.get("bands", ["#ff8ad8", "#9fe8ff", "#d8b4ff"])
        gap = a.get("gap", 0.55)
        for sx in (-1, 1):
            x = sx * (gap / 2 + (1.0 - gap / 2) / 2)
            for k, col in enumerate(cols):
                box(f"Holo{sx}_{k}", (0.62, 0.03, 0.16), (x, -0.61, 3.5 - 0.42 * k), fixed(f"holo{k}", col, 0.15, 0.35), t, bevel=0.0,
                    rot=(0, sx * 28, 0))
        sh = fixed("sequinshine", "#ffffff", 0.2, 0.0, "#ffe6fa", 2.0)
        for k, (x, z) in enumerate([(-0.72, 3.75), (0.82, 3.3), (-0.6, 2.45), (0.66, 2.2), (0.9, 3.85)]):
            star(f"Seq{k}", 0.1, 0.045, 0.03, (x, -0.63, z), sh, t, bevel=0.0)
        for side, x in (("Left", 1.5), ("Right", -1.5)):
            star(f"SeqArm{side}", 0.11, 0.05, 0.03, (x + (0.56 if x > 0 else -0.56), -0.1, 3.4), sh, P[side + "Arm"], rot=(90, 0, 90), bevel=0.0)

    def a_bolts(P, a):
        """Lightning jacket: glowing zig-zag bolts down both front panels, the back and the sleeves."""
        t = P["torso"]
        c = fixed("boltshine", a.get("color", "#7fe0ff"), 0.3, 0.0, a.get("color", "#7fe0ff"), 2.2)

        def bolt(name, x, y, z, s, parent, flip=False):
            """Classic lightning bolt: a flat extruded polygon facing -Y (or +Y with flip)."""
            import bmesh
            pts = [(0.02, 0.5), (0.3, 0.5), (0.1, 0.1), (0.3, 0.1), (-0.14, -0.58), (0.0, -0.06), (-0.2, -0.06)]
            bm = bmesh.new()
            d = 0.03
            ring = [bm.verts.new(((-u if flip else u) * s, -d / 2, v * s)) for u, v in pts]
            f = bm.faces.new(ring if not flip else ring[::-1])
            ext = bmesh.ops.extrude_face_region(bm, geom=[f])
            bmesh.ops.translate(bm, vec=(0, d, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            ob = r6._obj(name, bm, c, None, bevel=0, smooth=False)
            ob.location = (x, y, z)
            r6._parent_keep(ob, parent)

        gap = a.get("gap", 0.5)
        for sx in (-1, 1):
            bolt(f"BoltF{sx}", sx * (gap / 2 + 0.36), -0.62, 3.0, 1.25, t)
        bolt("BoltBack", 0.0, 0.62, 3.0, 2.0, t, flip=True)
        for side, x in (("Left", 1.5), ("Right", -1.5)):
            box(f"SleeveZap{side}", (0.03, 0.1, 1.1), (x + (0.57 if x > 0 else -0.57), -0.05, 3.2), c, P[side + "Arm"], bevel=0.0,
                rot=(18, 0, 0))

    castlib_v2.ACCESSORIES.update({"big_bow": a_big_bow, "sequins": a_sequins, "bolts": a_bolts})
    specs = json.load(open(os.path.join(ROOT, "cast", "bvg", "heroes.json")))
    os.makedirs(OUT_CAST, exist_ok=True)
    wear = {}
    for s in specs:
        p = os.path.join(OUT_CAST, f"{s['id']}.glb")
        castlib_v2.build(s, p)
        wear[s["id"]] = {"asset": f"cast/bvg/{s['id']}", "wear": s["wear"], "scale": s["build"].get("scale", 1.0)}
        print(s["id"], os.path.getsize(p) // 1024, "KB")
    json.dump(wear, open(os.path.join(OUT_CAST, "wear.json"), "w"), indent=1)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not only or "heroes" in only:
        heroes()
    for nm, fn in ITEMS.items():
        if only and nm not in only:
            continue
        r6.reset()
        root = empty(nm)
        fn(root)
        r6.export(os.path.join(OUT, f"{nm}.glb"))
        print(nm, os.path.getsize(os.path.join(OUT, f"{nm}.glb")) // 1024, "KB")
