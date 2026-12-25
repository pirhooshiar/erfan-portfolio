"""Ranked Villain (series): the shared world. Cast, costumes, the floating RANK badge, the sets, the props and the film runner.
Every episode is two small files: villainN.py (`import villain_world as VW; VW.film(shots_file, END)`) and villainN_shots.py (the shots, on the voice clock).
Reuse from an episode's shots file (everything here is in scope there):
  sets   : @shot(name, t0, set) with set in SETS: hall (ranking machine), home (Milo's street), town (bank, jail, store, post office, park), school (front, garden, gym),
           bed (Milo's room), corr (school hallway), lunch (cafeteria).  A new place = one build_<name>() here + one line in SETS.
  people : act(who, x, y, rot, t, pose, face, wear=("cape",)), wk(...) walking; cast names are in cast.CAST (vmilo, vmom, vdad, skye, dustin, tiny, big1-3, granny, cop1-2,
           crook1-3, principal, teacher, numberone, brick, captain + the older films' kids as extras). SCALE has their sizes, KIT their costumes.
  rank   : badge(rig, "#300", label="VILLAIN", col="red", age=seconds_since_it_changed, slot=0..5)  the number over a head; always turned to the camera.
  machine: screen("VILLAIN", "red") / screen("HERO", "blue");  props: use("book"), use("cart") ... then at(e, loc, rot, s).
Local CPU test renders (Mesa llvmpipe) need `sysctl -w vm.max_map_count=4000000` first (see onelie.py)."""
import argparse, math, random, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector as V, noise
from PIL import Image, ImageDraw
import film as F, cast
from film import M, box, cyl, blob, light, aim, house, tree, text, mesh, link, ez, back, keyed, walk, run, alive, mixp
# ================================================================= the cast (new entries only; never edit the ones in cast.py)
cast.CAST.update({
 "vmilo": dict(skin="#efc3a0", hair=("#4a2a16", "#8a5530", "#c98a50"), style="messy", cloth="#3d9be0", cloth2="#3187c8", glow="#f7f2e6", glow2="#ffffff", legs="#2f456e"),
 "vmom": dict(skin="#ecba98", hair=("#3a1f12", "#7a4526", "#b0703c"), style="long", cloth="#e8845a", cloth2="#d0704a", glow="#fbf1dc", glow2="#ffffff", legs="#4a5a80"),
 "vdad": dict(skin="#e6b28c", hair=("#3a2416", "#70482c", "#a06c44"), style="short", cloth="#5b8f6a", cloth2="#4c7a5a", glow="#24382c", glow2="#e8dfc4", legs="#5a5348", plaid=1, stubble=1),
 "skye": dict(skin="#d9a47c", hair=("#14121c", "#2a2836", "#4c4a60"), style="long", cloth="#f2f4f8", cloth2="#dfe4ec", glow="#3f7fe0", glow2="#9fc4ff", legs="#2f4fa8"),
 "dustin": dict(skin="#f0c8a8", hair=("#7a5528", "#c4934a", "#ecc67c"), style="curly", cloth="#8fbf4a", cloth2="#7aa83c", glow="#f4ead8", glow2="#ffffff", legs="#6a5a48"),
 "tiny": dict(skin="#c98d62", hair=("#1c1110", "#46281f", "#744534"), style="curly", cloth="#f2a03a", cloth2="#d98a2a", glow="#fff6e0", glow2="#ffffff", legs="#3a5a8a"),
 "big1": dict(skin="#e2ab84", hair=("#111118", "#262633", "#454559"), style="choppy", cloth="#5a3a6e", cloth2="#4a2e5c", glow="#1c1622", glow2="#b9a0d0", legs="#26262e"),
 "big2": dict(skin="#8a5a3c", hair=("#140c08", "#33201a", "#5a3a2a"), style="curly", cloth="#8a3a2e", cloth2="#742e24", glow="#22140f", glow2="#e0b090", legs="#33333c"),
 "big3": dict(skin="#f1c9a8", hair=("#6a4a2a", "#a8783e", "#d8a860"), style="short", cloth="#3f5a44", cloth2="#334a38", glow="#18241a", glow2="#b8d0a8", legs="#2a2a30"),
 "granny": dict(skin="#e8c0a4", hair=("#8d8d96", "#c9c9d0", "#f0f0f4"), style="curly", cloth="#a880c8", cloth2="#916bb0", glow="#3a2a4a", glow2="#efe2fa", legs="#6a5a78", plaid=1),
 "cop1": dict(skin="#e6b28c", hair=("#2a1a12", "#5a3a26", "#8a6040"), style="short", cloth="#2f55b8", cloth2="#27489c", glow="#f2c14e", glow2="#fff0b0", legs="#1f2f6a"),
 "cop2": dict(skin="#b06a44", hair=("#120c0a", "#2a1c16", "#4a3028"), style="choppy", cloth="#2f55b8", cloth2="#27489c", glow="#f2c14e", glow2="#fff0b0", legs="#1f2f6a"),
 "crook1": dict(skin="#e4b48e", hair=("#33281f", "#5d4a3b", "#8a7868"), style="short", cloth="#eeeeea", cloth2="#d8d8d4", glow="#eeeeea", glow2="#eeeeea", legs="#e6e6e2", stubble=1),
 "crook2": dict(skin="#d9a07a", hair=("#1a1412", "#3a2e2a", "#5c4a44"), style="curly", cloth="#eeeeea", cloth2="#d8d8d4", glow="#eeeeea", glow2="#eeeeea", legs="#e6e6e2"),
 "crook3": dict(skin="#f0c8a8", hair=("#5a2a16", "#9a4a26", "#c8743a"), style="choppy", cloth="#eeeeea", cloth2="#d8d8d4", glow="#eeeeea", glow2="#eeeeea", legs="#e6e6e2", stubble=1),
 "principal": dict(skin="#e9c0a0", hair=("#5a554e", "#8a857c", "#b8b2a6"), style="short", cloth="#7a5a44", cloth2="#684a38", glow="#7a5a44", glow2="#684a38", legs="#4a3a30", suit=1),
 "teacher": dict(skin="#d9a47c", hair=("#2a1410", "#5a2e20", "#8a4a34"), style="long", cloth="#3fa392", cloth2="#348a7c", glow="#f7efe0", glow2="#ffffff", legs="#4a4f6a"),
 "numberone": dict(skin="#f1c9a8", hair=("#111118", "#262633", "#454559"), style="short", cloth="#16151d", cloth2="#1f1d28", glow="#2b2836", glow2="#3a3646", legs="#121118", coat=1, gloves=1),
 "brick": dict(skin="#c98d62", hair=("#14121c", "#2c2838", "#4a4658"), style="choppy", cloth="#3a3d4c", cloth2="#30333f", glow="#d8483a", glow2="#ff8a70", legs="#23242c"),
 "captain": dict(skin="#e8b890", hair=("#8a6020", "#d0a040", "#f4d880"), style="short", cloth="#f4f6fa", cloth2="#dfe3ea", glow="#f2b830", glow2="#fff0b0", legs="#2f6fd0"),
})
SCALE = dict(vmilo=.86, skye=.86, dustin=.86, tiny=.6, big1=1.0, big2=1.03, big3=.98, granny=.9, principal=1.06, teacher=1.0, numberone=1.18, brick=1.3, captain=1.2, kid2=.85, curly=.85, junie=.86, finn=.86, ben=.88, june=.86, sam=.86)
# ---------------------------------------------------------------- costumes: painted over the approved clothes, plus a few stuck-on pieces
def _stripes(im, part, side):  # jail stripes
    d = ImageDraw.Draw(im, "RGBA"); W, H = im.size; end = {"torso": .93, "arm": .74, "leg": .8}[part]; n = {"torso": 6, "arm": 5, "leg": 5}[part]; h = end * H / n
    for i in range(n): d.rectangle((0, i * h + h * .5, W, i * h + h), fill=(30, 30, 38, 235))
    return im
def _star(im, part, side):  # hero police: a gold star on the chest, a dark belt
    if part != "torso": return im
    d = ImageDraw.Draw(im); W, H = im.size; d.rectangle((0, .8 * H, W, .9 * H), fill=(22, 26, 48)); d.rectangle((W * .44, .79 * H, W * .56, .91 * H), fill=(236, 190, 70), outline=(60, 44, 10), width=6)
    if side == "f": cx, cy, r = W * .72, H * .2, W * .085; d.polygon([(cx + r * (1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5), cy - r * (1 if k % 2 == 0 else .42) * math.cos(k * math.pi / 5)) for k in range(10)], fill=(244, 200, 72), outline=(70, 50, 10))
    return im
def repaint(r, fn, tag):
    """fn(PIL image, part, side) paints over every clothes panel of a finished rig"""
    for o in r.objs:
        part = o.name.split(".")[0]
        if o.type != "MESH" or part not in ("torso", "arm", "leg"): continue
        for i, sl in enumerate(o.material_slots[:4]):
            n = next((n for n in sl.material.node_tree.nodes if n.type == "TEX_IMAGE"), None)
            if not n: continue
            src = bpy.path.abspath(n.image.filepath); dst = src[:-4] + f"_{tag}.png"
            if not os.path.exists(dst): fn(Image.open(src).convert("RGB"), part, "fblr"[i]).save(dst)
            n.image = bpy.data.images.load(dst)
def _sphere(loc, s, m, seg=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2 + 2, radius=1, location=loc); o = bpy.context.object; o.scale = s if hasattr(s, "__len__") else (s,) * 3; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
def cape_mesh(col, fly=0.0, length=2.5, w=.96, name="cape", collar=None):
    """a cape in character space: hangs from the shoulders down the back (fly 1 = streaming straight back, for runners)"""
    N, K = 10, 12; vs = []; m = cast.mat(name, col, rough=.8, glow=.06)
    for j in range(K + 1):
        v = j / K
        for i in range(N + 1): u = i / N - .5; x = u * 2 * w * (1 + .06 * v); vs.append((x, .58 + (.34 + 2.3 * fly) * v ** 1.2 + .05 * math.sin(u * 9 + v * 4) * v, 4.0 - length * v * (1 - .62 * fly) + .04 * math.cos(u * 7) * v))
    fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(K) for i in range(N)]; o = cast.obj(name, vs, fs, [m], smooth=True); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .04
    c = cast.limbbox((0, .2, 4.03), (2.02, .86, .08), m, bevel=.03); k = cast.limbbox((0, -.53, 3.86), (.34, .08, .2), cast.mat("clasp", "#e8b84a", rough=.3, metal=.7), bevel=.03); out = [o, c, k]
    if collar:  # a standing collar behind the head
        vs = []; n = 16
        for i in range(n + 1): a = math.radians(-112 + 224 * i / n); q = .55 + .45 * abs(math.sin(a)); vs += [(1.02 * math.sin(a), .1 + .62 * math.cos(a), 4.0), (1.3 * math.sin(a), .1 + .86 * math.cos(a), 4.0 + .95 * q)]
        c2 = cast.obj("collar", vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], [cast.mat("collarin", collar, rough=.8, glow=.1), m], smooth=True); s2 = c2.modifiers.new("s", "SOLIDIFY"); s2.thickness = .05; s2.offset = 1; s2.material_offset = 1; out.append(c2)
    return out
def dress(r):
    """costume pieces by cast name (KIT). Optional pieces (worn only in some shots) go in r.opt[name]"""
    k = KIT.get(r.who, {}); before = set(bpy.data.objects); r.opt = {}; B = (0, 0, 2); NK = (0, 0, 4.02)
    if "paint" in k: repaint(r, k["paint"], k["paint"].__name__)
    if "cape" in k: [cast.hang(o, r.body, B) for o in cape_mesh(*k["cape"])]
    if "optcape" in k: r.opt["cape"] = [cast.hang(o, r.body, B) for o in cape_mesh(*k["optcape"], name="blackcape", collar="#c8201c")]
    if k.get("glasses"):
        g = cast.mat("glasses", "#1c1a22", rough=.3)
        for m in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.15, minor_radius=.024, major_segments=24, minor_segments=8, location=(m * .185, -.63, 4.72), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(g); cast.hang(o, r.neck, NK)
        cast.hang(cast.limbbox((0, -.63, 4.74), (.1, .03, .03), g, bevel=0), r.neck, NK)
    if k.get("bun"): cast.hang(_sphere((0, .38, 5.5), (.3, .3, .26), cast.mat("bun", cast.CAST[r.who]["hair"][1], rough=.8, glow=.1)), r.hairp, (0, 0, 4.97))
    if k.get("gluemouth"): r.opt["glue"] = [cast.hang(_sphere(p, q, cast.mat("glue", "#fbfbf4", rough=.3, glow=.25), 12), r.neck, NK) for p, q in (((.2, -.615, 4.4), (.1, .03, .08)), ((.3, -.61, 4.27), (.06, .03, .1)), ((-.04, -.615, 4.33), (.13, .03, .06)), ((-.22, -.61, 4.38), (.07, .03, .06)))]
    if k.get("eyes"):  # two small red lights inside the hood (the face is never seen)
        for m in (-1, 1): o = _sphere((m * .2, -.62, 4.72), (.07, .03, .045), cast.mat("eye", "#ff3a2a", emit="#ff3a2a", es=3)); o.name = "hoodeye"; cast.hang(o, r.neck, NK)
    r.objs += [o for o in bpy.data.objects if o not in before]
KIT = dict(crook1=dict(paint=_stripes), crook2=dict(paint=_stripes), crook3=dict(paint=_stripes), cop1=dict(paint=_star, cape=("#d8362e", 1.0, 2.5, .9)), cop2=dict(paint=_star, cape=("#d8362e", 1.0, 2.5, .9)),
           granny=dict(glasses=1, bun=1), dustin=dict(gluemouth=1), principal=dict(glasses=1), teacher=dict(glasses=1), numberone=dict(eyes=1), vmilo=dict(optcape=("#15131b", .12, 2.9, 1.0)), captain=dict(paint=_star, cape=("#2f6fd0", .15, 2.9, 1.0)))
def pale(r, on=True):
    """'they went white': swap a rig's face + head skin for a pale scared one"""
    if not hasattr(r, "_pale"):
        keep = cast.LOOK; cast.LOOK = {"trim": "#3a3648", **cast.CAST[r.who], "skin": "#f3f1ee"}; r._pale = (cast.mat("pale_face", img=cast.block_face("scared"), rough=.6), cast.mat("pale_skin", "#f3f1ee", rough=.6, glow=.16), r.head.material_slots[1].material); cast.LOOK = keep
        [F.fogged(m) for m in r._pale[:2]]
    if on: r.head.material_slots[0].material = r._pale[0]
    r.head.material_slots[1].material = r._pale[1] if on else r._pale[2]
# ================================================================= the rank badge: "#1000" + a small label on a dark plate, floating over a head, always facing the camera
R = {}; X = {}; MV = {}; SHOTS = []; A = None
class Rank:
    def __init__(s, i):
        F.CUR[0] = "ranks"; s.e = F.empty("rank", (0, 0, -80)); link(s.e); s.plate = box((0, 0, 0), (3.5, .14, 1.7), M("#14121c", rough=.5, var=.02, fogon=False), bevel=.22, parent=s.e); s.rim = box((0, .05, 0), (3.72, .12, 1.92), X["glow"]["red"], bevel=.26, parent=s.e)
        s.tip = mesh([(-.32, 0, -.9), (.32, 0, -.9), (0, 0, -1.34)], [(0, 1, 2)], X["glow"]["red"], parent=s.e); s.num = text("#1000", (0, -.1, .2), 1.0, X["ink"]["red"], (90, 0, 0), ext=.04); s.num.parent = s.e; s.lab = text("VILLAIN", (0, -.1, -.52), .3, X["ink"]["white"], (90, 0, 0), ext=.03); s.lab.parent = s.e
    def put(s, pos, camloc, txt, label, col, k):
        s.e.location = pos; s.e.rotation_euler = (V(camloc) - V(pos)).to_track_quat("-Y", "Z").to_euler(); s.e.scale = (k,) * 3; s.num.data.body = txt; s.num.data.size = min(1.0, 5.0 / max(1, len(txt))); s.lab.data.body = label; s.lab.data.size = min(.3, 4.6 / max(1, len(label)))
        s.num.data.materials[0] = X["ink"][col]; s.rim.data.materials[0] = s.tip.data.materials[0] = X["glow"][col]; s.lab.data.materials[0] = X["ink"]["gold" if label not in ("VILLAIN", "HERO") else "white"]
def badge(r, txt, label="VILLAIN", col="red", age=9.0, slot=0, k=None, dz=0.0, off=(0, 0, 0)):
    """show a rank over rig r (resolved after the shot has set its camera); age = seconds since the number changed (it pops); k = size (default: grows with distance so it stays readable)"""
    X["badges"].append((slot, r, txt, label, col, age, k, dz, off))
def _badges():
    F.COL["ranks"].hide_render = False; bpy.context.view_layer.update(); c = X["loc"]
    for b in X["ranks"]: b.e.location = (0, 0, -80)
    for slot, r, txt, label, col, age, k, dz, off in X["badges"]:
        s = r.root.scale.z if r is not None else 1; p = (r.neck.matrix_world.translation if r is not None else V((0, 0, 0))) + V(off); d = (c - p).length; k = k or max(.56, min(1.15, d / 16)); pop = 1 + .22 * max(0, 1 - age / .3) ** 2  # the pop grows from the middle of the plate (in a close-up it must not leave the frame, even with the caption's punch-in)
        X["ranks"][slot].put(p + V((0, 0, 1.75 * s + 1.42 * k + dz)) if r is not None else p, c, txt, label, col, k * pop)
def screen(txt="", col="grey", size=None):  # the machine's screen
    if "scr" not in X: return
    o = X["scr"]; o.data.body = txt; n = txt.count("\n") + 1; o.data.size = size or min(1.8 if n == 1 else 1.3, 11.6 / max(1, max(len(q) for q in txt.split("\n")))); o.data.materials[0] = X["ink"][col]; X["scr_rim"].data.materials[0] = X["glow"][col]
    for b, c in X.get("beacons", ()): b.data.materials[0] = X["glow"][c if c == col else "off"]
def inks():
    X["ink"] = dict(red=M("#ff2020", emit=1.35, fogon=False), blue=M("#2a78ff", emit=1.4, fogon=False), white=M("#ffffff", emit=1.0, fogon=False), gold=M("#ffcf3a", emit=1.2, fogon=False), grey=M("#6a7184", emit=.7, fogon=False))
    X["glow"] = dict(red=M("#ff2a2a", emit=1.6, fogon=False), blue=M("#3a8aff", emit=1.6, fogon=False), grey=M("#8a93a8", emit=.5, fogon=False), gold=M("#ffcf3a", emit=1.3, fogon=False), white=M("#ffffff", emit=1.0, fogon=False), off=M("#3a3f4e", rough=.4, var=.03))
# ================================================================= small builders
def checker(c1, c2, scale=.25, rough=.6):
    m = bpy.data.materials.new("chk"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; N = t.nodes.new; tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); cb = N("ShaderNodeCombineXYZ"); ck = N("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = scale; ck.inputs["Color1"].default_value = cast.lin(c1); ck.inputs["Color2"].default_value = cast.lin(c2); cb.inputs[2].default_value = .5; t.links.new(tc.outputs["Object"], sp.inputs[0]); t.links.new(sp.outputs[0], cb.inputs[0]); t.links.new(sp.outputs[1], cb.inputs[1]); t.links.new(cb.outputs[0], ck.inputs["Vector"]); t.links.new(ck.outputs["Color"], b.inputs["Base Color"]); return F.fogged(m)
def quad(x0, y0, x1, y1, m, z=0.0): return mesh([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m)
GRASS = lambda: M("#7ccb58", var=.1, scale=.45, rough=.95); ASPH = lambda: M("#5a6072", var=.1, scale=.8); WALK = lambda: M("#cfd2d8", var=.07); TRIM = lambda: M("#f4efe4", var=.04)
def outdoors(ox, oy=0, seed=0, hills=True):
    r = random.Random(seed); quad(ox - 170, oy - 150, ox + 170, oy + 190, GRASS(), -.04); cm = M("#ffffff", var=.03, rough=1, fogon=False)
    for i in range(9): x, y, z, s = ox + r.uniform(-150, 150), oy + r.uniform(70, 170), r.uniform(42, 70), r.uniform(7, 12); [blob((x + k * s * .8, y, z + (k % 2) * s * .2), (s, s * .7, s * .5), cm, i * 5 + k, None, .2, 2) for k in range(3)]
    if hills: [blob((ox + x, oy + y, -q * .55), (q, q * .9, q * .5), M("#8ed26a", var=.12, scale=.2), i, None, .25, 2) for i, (x, y, q) in enumerate([(-70, 110, 44), (10, 130, 58), (85, 112, 46), (150, 96, 40), (-140, 92, 44)])]
def flower(x, y, c, z=0.0, s=1.0, parent=None):
    box((x, y, z + .45 * s), (.07, .07, .9 * s), M("#3f8a3c"), bevel=0, parent=parent); blob((x, y, z + .95 * s), (.26 * s, .26 * s, .2 * s), M(c, var=.1), int(x * 7 + y * 3) % 50, parent, .18, 1); blob((x, y - .02, z + 1.0 * s), .1 * s, M("#ffd84a"), 1, parent, .05, 1)
def bush(x, y, s=1.0, seed=0, c="#3f9a4a"): return blob((x, y, .55 * s), (1.1 * s, .9 * s, .8 * s), M(c, var=.25), seed, None, .3, 2)
def fence(x0, x1, y, c="#f4efe4"):
    x = x0
    while x < x1: box((x, y, .95), (.34, .12, 1.7), M(c)); x += .52
    box(((x0 + x1) / 2, y, 1.25), (x1 - x0, .1, .16), M("#e4ded0")); box(((x0 + x1) / 2, y, .6), (x1 - x0, .1, .16), M("#e4ded0"))
def mailbox(x, y, c="#d8483a"):
    mb = F.empty("mail", (x, y, 0)); link(mb); box((0, 0, 1.35), (.24, .24, 2.7), M("#6a4a34"), parent=mb); bx = M(c, rough=.45)
    [box(p, s, bx, parent=mb) for p, s in (((0, 0, 2.75), (1.1, 1.7, .1)), ((-.52, 0, 3.2), (.08, 1.7, .9)), ((.52, 0, 3.2), (.08, 1.7, .9)), ((0, 0, 3.65), (1.1, 1.7, .1)), ((0, .82, 3.2), (1.1, .08, .9)))]; box((.62, .2, 3.6), (.06, .14, .7), M("#f2c14e"), parent=mb); box((0, -.95, 2.5), (1.0, .08, .9), bx, rot=(math.radians(-70), 0, 0), parent=mb); return mb
def bench(x, y, rot=0):
    E = F.empty("bench", (x, y, 0)); link(E); E.rotation_euler = (0, 0, math.radians(rot)); w = M("#9a6a3c", var=.1); box((0, 0, 1.1), (3.4, 1.0, .18), w, parent=E); box((0, .5, 1.7), (3.4, .16, .9), w, parent=E); [box((sx * 1.4, 0, .55), (.16, 1.0, 1.1), M("#2a2d38"), parent=E) for sx in (-1, 1)]; return E
def balloons(x, y, cols, seed=0, z=7.0):
    r = random.Random(seed)
    for i, c in enumerate(cols): px, py, pz = x + r.uniform(-.7, .7), y + r.uniform(-.4, .4), z + i * .8 + r.uniform(0, .5); _b = _sphere((px, py, pz), (.62, .62, .76), M(c, rough=.3, var=.03), 16); link(_b); cyl((px, py, pz - .76), (x, y, .3), .012, .012, M("#f4f4f4"), 5)
    box((x, y, .15), (.4, .4, .3), M("#3a3f4e"))
def sign(s, loc, size, rz=0, board=None, bc="#f4efe2", ink="#2a1a10", emit=0, post=0):
    """a real 3D text sign on a board; rz: 0 faces -y, 90 faces +x, -90 faces -x"""
    E = F.empty("sign", loc); link(E); E.rotation_euler = (0, 0, math.radians(rz)); w, h = board or (len(s) * size * .72 + size, size * 1.7)
    box((0, .06, 0), (w, .12, h), M(bc, var=.04, rough=.6), bevel=.04, parent=E); text(s, (0, -.03, 0), size, M(ink, emit=emit, fogon=not emit) if emit else M(ink, var=.02), (90, 0, 0), ext=.04).parent = E
    if post: box((0, .1, -h / 2 - post / 2), (.16, .14, post), M("#7a5a3c"), parent=E)
    return E
def shop(x, y, rot, wall_c, name, sign_c, w=12, d=9, h=7.2, awn=None, seed=0, door_c="#5a3a34", trim="#f4efe4", win=((-4.6, 1.2, -1.9, 5.4, 1), (1.9, 1.2, 4.6, 5.4, 1)), door=True, size=.9):
    P = house(x, y, rot, wall_c, "#000000", trim=trim, w=w, d=d, h=h, opens=list(win), seed=seed, door=door, door_c=door_c, roof=False); f = -d / 2; T = M(trim, var=.04)
    box((0, 0, h + .15), (w + .5, d + .5, .3), M("#5a6070"), parent=P); box((0, f - .2, h + .55), (w + .6, .3, .5), T, parent=P); box((0, f - .3, h + 1.5), (w * .8, .3, 1.6), M(sign_c, rough=.4, var=.05), parent=P); text(name, (0, f - .48, h + 1.5), size, M("#fff8e8", emit=.6, fogon=False), (90, 0, 0)).parent = P
    for q in win: box(((q[0] + q[2]) / 2, f + .1, (q[1] + q[3]) / 2), (q[2] - q[0] + .2, .08, q[3] - q[1] + .2), M("#6fa8d8", rough=.15, var=.05), parent=P, bevel=0)
    if awn: box((0, f - 1.3, 6.1), (w * .72, 2.6, .12), M(awn, rough=.6), rot=(math.radians(14), 0, 0), parent=P); [box((sx * w * .34, f - 2.4, 5.3), (.1, .1, 1.5), T, parent=P) for sx in (-1, 1)]
    return P
def cart_mesh(P, c="#b8bec8"):
    """a shopping cart under empty P: the handle is at y +1.05, z 2.5; it rolls toward -y"""
    g = M(c, rough=.3, metal=.6, var=.03); box((0, -.2, 1.25), (1.5, 2.2, .07), g, parent=P)
    for z in (1.6, 1.95, 2.3): [box((sx * .75, -.2, z), (.06, 2.2, .07), g, parent=P, bevel=0) for sx in (-1, 1)]; [box((0, yy, z), (1.5, .06, .07), g, parent=P, bevel=0) for yy in (-1.3, .9)]
    [box((sx * .75, yy, 1.78), (.07, .07, 1.1), g, parent=P, bevel=0) for sx in (-1, 1) for yy in (-1.3, -.55, .2, .9)]; [box((xx, yy, 1.78), (.05, .05, 1.1), g, parent=P, bevel=0) for xx in (-.38, 0, .38) for yy in (-1.3, .9)]
    [cyl((sx * .7, .9, 1.25), (sx * .7, 1.1, 2.5), .05, .05, g, 6, P) for sx in (-1, 1)]; cyl((-.8, 1.1, 2.5), (.8, 1.1, 2.5), .08, .08, M("#d8362e", rough=.4), 8, P); [box((sx * .62, yy, .72), (.08, .08, 1.0), g, parent=P, bevel=0) for sx in (-1, 1) for yy in (-1.1, .7)]; box((0, -.2, .62), (1.3, 1.9, .06), g, parent=P)
    for sx in (-1, 1):
        for yy in (-1.1, .7): bpy.ops.mesh.primitive_cylinder_add(radius=.2, depth=.12, vertices=14, location=(sx * .62, yy, .2), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; link(o); o.parent = P; o.data.materials.append(M("#22242c"))
# ================================================================= the places. Each sits at its own origin; the main camera looks +y (town: -x)
HX, OX, TX, SX, BX, CX, LX = 0.0, 200.0, 400.0, 600.0, 800.0, 1000.0, 1200.0
PLAT = (0.0, 4.6, .36)  # where a kid stands to be ranked
def build_hall():
    F.CUR[0] = "hall"; W = M("#d5deee", var=.04, scale=.3); T = TRIM(); NV = M("#27304c", rough=.5, var=.06); ST = M("#7f93c4", rough=.45, metal=.25, var=.06); DK = M("#2a3350", rough=.4, var=.05)
    quad(-40, -70, 40, 16, checker("#f3ecdc", "#cfdcf0", .3), -.02); box((0, -16, .02), (4.6, 38, .05), M("#c8392b", var=.08), bevel=0); box((0, 14.3, 16), (90, .6, 32), W, bevel=0); box((0, 13.9, 2.2), (90, .3, 4.4), M("#93a6cc", var=.05), bevel=0); box((0, 13.85, 4.5), (90, .4, .3), T)
    for s in (-1, 1):
        box((s * 36, -20, 16), (.6, 80, 32), W, bevel=0); box((s * 35.6, -20, 2.2), (.3, 80, 4.4), M("#93a6cc", var=.05), bevel=0)
        box((s * 14.7, 13.6, 14), (5.2, .2, 13), M("#eef8ff", emit=1.25, fogon=False), bevel=0); box((s * 14.7, 13.5, 14), (.22, .3, 13), T); [box((s * 14.7, 13.5, z), (5.6, .3, .22), T) for z in (7.5, 11, 14, 17, 20.5)]; [box((s * 14.7 + q * 2.7, 13.5, 14), (.22, .3, 13.2), T) for q in (-1, 1)]
        box((s * 8.9, 13.55, 14.5), (3.0, .15, 13), M("#c8392b" if s < 0 else "#2f6fd0", var=.1), bevel=0); text("V" if s < 0 else "H", (s * 8.9, 13.42, 17), 2.2, M("#1a1420" if s < 0 else "#f6d060", var=.02), (90, 0, 0)); mesh([(s * 8.9 - 1.5, 13.55, 8), (s * 8.9 + 1.5, 13.55, 8), (s * 8.9, 13.55, 6.6)], [(0, 1, 2)], M("#c8392b" if s < 0 else "#2f6fd0", var=.1))
        for y in range(-26, 2, 7): cyl((s * 3.4, y, 0), (s * 3.4, y, 2.3), .12, .1, M("#d8b04a", rough=.3, metal=.7), 10); blob((s * 3.4, y, 2.42), .2, M("#e8c05a", rough=.3, metal=.7), 1, None, .02, 2); cyl((s * 3.4, y, 0), (s * 3.4, y, .12), .42, .42, M("#d8b04a", rough=.3, metal=.7), 14)
        for y in range(-26, -5, 7): cyl((s * 3.4, y, 2.05), (s * 3.4, y + 7, 2.05), .07, .07, M("#b02a2a", var=.1), 8)
    for x in (-18.2, -11.2, -6.6, 6.6, 11.2, 18.2): cyl((x, 13.2, 0), (x, 13.2, 25), .8, .7, T, 16); box((x, 13.2, .5), (2.2, 2.2, 1), T); box((x, 13.2, 25.3), (2.4, 2.4, .8), T)
    X["rday"] = [box((0, 13.6, 20.6), (13, .3, 2.8), M("#27304c", var=.05)), text("RANKING DAY", (0, 13.4, 20.6), 1.5, M("#f6d060", emit=.7, fogon=False), (90, 0, 0))]  # a shot can lift the banner out of sight (X["rday"][i].location.z = 60; put back every frame)
    for k in range(36): x = -26.5 + k * 1.5; z = 24.2 - 1.0 * math.sin(math.pi * ((k % 12) + .5) / 12); mesh([(x - .5, 13.5, z), (x + .5, 13.5, z), (x, 13.5, z - 1.3)], [(0, 1, 2)], M(("#e05a3a", "#f2c14e", "#4aa3df", "#8fd36a")[k % 4]))
    board(-25.5, 13.7, "TOP VILLAINS", ["#1  ? ? ?", "#2  THE CUTTER", "#3  DR. NOBODY", "#12  BRICK", ". . ."], "red"); X["milorow"] = text("#1000  MILO", (-25.5, 13.5, 5.6), .66, X["ink"]["red"], (90, 0, 0)); box((-25.5, 13.58, 5.6), (8.2, .1, 1.2), M("#2b3352"), bevel=.1)
    board(25.5, 13.7, "TOP HEROES", ["#1  CAPTAIN BRIGHT", "#2  SUNNY SUE", "#3  GOOD GUS", ". . ."], "blue")
    balloons(-20.5, 11.5, ("#e05a3a", "#f2c14e", "#d8483a"), 1); balloons(20.5, 11.5, ("#4aa3df", "#f2c14e", "#3f7fe0"), 2); balloons(-31, 6, ("#e05a3a", "#8fd36a"), 3, 6); balloons(31, 6, ("#4aa3df", "#f2c14e"), 4, 6)
    # the machine: plinth, body with a control panel and one eye, the big screen on top, antennae
    cyl((0, PLAT[1], 0), (0, PLAT[1], .3), 2.4, 2.4, NV, 32); cyl((0, PLAT[1], .3), (0, PLAT[1], .345), 2.15, 2.15, M("#6fe0ff", emit=1.1, fogon=False), 32); cyl((0, PLAT[1], .345), (0, PLAT[1], .36), 1.9, 1.9, NV, 32)
    box((0, 10.4, .4), (9.6, 5.6, .8), DK, bevel=.2); box((0, 10.4, 3.7), (6.6, 3.6, 6.0), ST, bevel=.4); box((0, 8.56, 2.9), (4.4, .12, 2.6), DK, bevel=.1)
    for i, c in enumerate(("#ff5a4a", "#f2c14e", "#6fe0ff", "#8fd36a", "#f2c14e", "#ff5a4a")): box((-1.5 + i * .6, 8.46, 3.5), (.34, .1, .34), M(c, emit=1.2, fogon=False), bevel=.06)
    box((0, 8.46, 2.4), (2.6, .1, .26), M("#0c0e16")); [box((sx * 2.75, 8.6, 3.7), (.5, .3, 4.6), DK, bevel=.1) for sx in (-1, 1)]; [cyl((sx * 3.3, 10.4, 5.2), (sx * 4.6, 10.4, 6.4), .3, .26, DK, 12) for sx in (-1, 1)]
    cyl((0, 8.75, 5.75), (0, 8.4, 5.75), .86, .86, DK, 28); e = _sphere((0, 8.42, 5.75), (.62, .3, .62), M("#6fe0ff", emit=1.5, fogon=False)); link(e); p = _sphere((0, 8.2, 5.75), (.24, .12, .24), M("#0c0e16", rough=.2)); link(p); X["eye"] = p
    box((0, 10.4, 7.4), (3.2, 2.4, 1.6), DK, bevel=.15); box((0, 10.0, 10.7), (11.2, 2.6, 5.2), DK, bevel=.3); X["scr_rim"] = box((0, 8.72, 10.7), (10.5, .1, 4.5), X["glow"]["grey"], bevel=.12); box((0, 8.66, 10.7), (10.0, .1, 4.0), M("#fff6ee", emit=1.05, fogon=False), bevel=.08)
    X["scr"] = text("", (0, 8.58, 10.66), 1.8, X["ink"]["grey"], (90, 0, 0), ext=.05); X["beacons"] = []
    for sx, c in ((-1, "red"), (1, "blue")): cyl((sx * 4.2, 10.2, 13.3), (sx * 4.8, 10.2, 15.2), .1, .08, DK, 8); b = _sphere((sx * 4.8, 10.2, 15.4), .42, X["glow"]["off"]); link(b); X["beacons"].append((b, c))
    bpy.ops.mesh.primitive_torus_add(major_radius=2.0, minor_radius=.07, major_segments=40, minor_segments=8, location=(0, PLAT[1], -9)); o = bpy.context.object; link(o); o.data.materials.append(M("#6fe0ff", emit=2.2, fogon=False)); X["scan"] = o
def board(x, y, title, rows, col):
    E = F.empty("board", (x, y, 0)); link(E); box((0, .1, 9.6), (9.6, .3, 13.4), M("#c8392b" if col == "red" else "#2f6fd0", var=.06), parent=E); box((0, 0, 9.6), (9.0, .3, 12.8), M("#1d2338", rough=.5, var=.04), parent=E); text(title, (0, -.2, 14.9), .82, X["ink"][col], (90, 0, 0)).parent = E
    for i, row in enumerate(rows): box((0, -.12, 13.1 - i * 1.5), (8.2, .1, 1.2), M("#2b3352"), parent=E, bevel=.1); text(row, (0, -.22, 13.1 - i * 1.5), .62 if len(row) < 15 else .5, X["ink"]["white"], (90, 0, 0)).parent = E
def build_home():
    F.CUR[0] = "home"; random.seed(5); outdoors(OX, 0, 1); box((OX, -10, 0), (190, 9.6, .06), ASPH(), bevel=0)
    for s in (-1, 1): box((OX, -10 + s * 5.9, .1), (190, 2.4, .24), WALK(), bevel=0); box((OX, -10 + s * 4.85, .12), (190, .24, .3), M("#e0dce2", var=.06), bevel=0)
    for i in range(40): box((OX - 90 + i * 4.4, -10, .04), (2.0, .26, .02), M("#f4e8b0", rough=.7), bevel=0)
    house(OX, 8, 0, "#f3dfae", "#c8553a", w=13, d=10, h=9.5, seed=3, door=True, door_c="#3f7fd0", number="10"); box((OX, -1.6, .03), (3.0, 7.2, .06), M("#e2dccc", var=.08), bevel=0)
    mailbox(OX + 4.9, -3.4); fence(OX - 7.4, OX - 2.4, -2.6); fence(OX + 2.4, OX + 7.4, -2.6)
    for k, x in enumerate((-22, 22, 44, -44)): a, b = (("#b9d7f2", "#3c5a8a"), ("#f2b8a8", "#8a3c3c"), ("#c8e6b0", "#4a6a3a"), ("#e8d0f0", "#6a4a8a"))[k]; house(OX + x, 9 + k % 2, 0, a, b, w=11 + k % 2, d=9, h=8.6 + k % 3 * .7, seed=30 + k, door_c=("#7a2f2a", "#2f5a6a", "#6a4a8a", "#3a6a4a")[k])
    for k, x in enumerate((-33, -11, 11, 33)): a, b = (("#f2e0a0", "#6a4038"), ("#a8d8d0", "#3a4a5c"), ("#f0c0a0", "#4a3a44"), ("#c0c8f0", "#38304e"))[k]; house(OX + x, -30, 180, a, b, w=11 + k % 3, d=9, h=8.8 + k % 3 * .8, seed=20 + k, door_c=("#2f5a6a", "#6a4a8a", "#3a6a4a", "#7a2f2a")[k])
    for i, (x, y) in enumerate([(-9.5, .5), (10.5, 1.5), (-31, -2), (31, -1), (14, -19), (-12, -20), (38, -20), (-36, -19), (56, -2)]): tree(OX + x, y, random.uniform(.9, 1.25), ("#3f9a4a", "#4aa850", "#2f8a44")[i % 3], i, 5 + i % 2)
    for i, (x, y) in enumerate([(-6, 3.6), (6.2, 3.8), (-11, -16.5), (17, -16), (28, -5), (-27, -5)]): bush(OX + x, y, random.uniform(.8, 1.2), i)
    for i in range(12): s = -1 if i % 2 else 1; flower(OX + s * (2.9 + (i // 2) * .8), -3.2 - (i % 3) * .18, ("#ff6a8a", "#ffffff", "#ffb03a", "#b07af0")[i % 4])
def build_town():
    F.CUR[0] = "town"; random.seed(11); outdoors(TX, 0, 2); box((TX, 20, 0), (9.6, 260, .06), ASPH(), bevel=0)
    for s in (-1, 1):
        box((TX + s * 6.1, 20, .1), (2.6, 260, .24), WALK(), bevel=0); box((TX + s * 4.85, 20, .12), (.24, 260, .3), M("#e0dce2", var=.06), bevel=0); box((TX + s * 8.6, 20, .05), (2.4, 260, .1), M("#d9d2c4", var=.08), bevel=0)
        for i in range(64): box((TX + s * 6.1, -90 + i * 2.6, .225), (2.6, .06, .01), M("#a8a4ae"), bevel=0)
    for i in range(44):
        if abs(-70 + i * 4.4) > 3.4: box((TX, -70 + i * 4.4, .04), (.26, 2.0, .02), M("#f4e8b0", rough=.7), bevel=0)
    for i in range(6): box((TX - 3.75 + i * 1.5, 0, .045), (.8, 3.6, .02), M("#f6f6f6", rough=.7), bevel=0)  # the crosswalk
    # left side (fronts face +x): STORE, BANK, a pocket park, JAIL, POST OFFICE. right side: CAFE, BOOKS, TOYS, BAKERY
    shop(TX - 14, -28, 90, "#f2d27a", "STORE", "#c8392b", seed=2, awn="#d8483a", door_c="#3a6a4a"); P = shop(TX - 14, 0, 90, "#e8e2d2", "BANK", "#2a5a4a", seed=1, door="open", door_c="#2a5a4a", h=8.2)
    E = F.empty("bank", (TX - 14, 0, 0)); link(E); E.rotation_euler = (0, 0, math.radians(90)); box((0, -1.2, 3.3), (3.6, .3, 6.6), M("#15131b"), parent=E, bevel=0); [cyl((sx * 2.4, -5.4, 0), (sx * 2.4, -5.4, 8.0), .42, .36, M("#f4efe4", var=.05), 16, E) for sx in (-1, 1)]; box((0, -5.4, 8.2), (6.4, 1.2, .5), M("#f4efe4"), parent=E)
    cyl((3.6, -4.7, 6.2), (3.6, -5.0, 6.2), .5, .5, M("#d8362e", rough=.3), 16, E); cyl((3.6, -5.0, 6.2), (3.6, -5.1, 6.2), .16, .16, M("#f2c14e", rough=.3, metal=.6), 10, E)
    for i in range(7): box((TX - 8.6 + i * 1.5 + random.uniform(-.2, .2), random.uniform(-1.2, 1.2), .08 + (.2 if i < 2 else 0)), (.5, .26, .03), M("#5ab860", var=.1), rot=random.uniform(0, 3), bevel=0)  # dropped bills
    J = shop(TX - 14, 28, 90, "#a9adb8", "", "#5a6070", seed=3, door="open", h=8.6, win=((-4.8, 2.6, -2.4, 5.2, 1), (2.4, 2.6, 4.8, 5.2, 1)), trim="#d8d8dc")
    E = F.empty("jail", (TX - 14, 28, 0)); link(E); E.rotation_euler = (0, 0, math.radians(90)); box((0, -1.6, 3.3), (3.6, .3, 6.6), M("#15131b"), parent=E, bevel=0); [box((sx * 3.6 + q * .38, -4.42, 3.9), (.1, .14, 2.7), M("#3a3f4e", metal=.5, rough=.4), parent=E, bevel=0) for sx in (-1, 1) for q in range(-3, 4)]
    X["jailsign"] = sign("JAIL", (TX - 9.2, 28, 7.5), 1.25, 90, (4.6, 2.0), "#f4efe2", "#1c1a22"); D = F.empty("jdoor", (TX - 9.38, 29.45, 0)); link(D); X["jaildoor"] = D; dm = M("#5a6474", rough=.4, metal=.4, var=.08); box((0, -1.45, 3.1), (.2, 2.9, 6.2), dm, parent=D); box((.12, -1.45, 4.6), (.06, 1.5, 1.2), M("#15131b"), parent=D, bevel=0)
    [box((.14, -1.45 + q * .34, 4.6), (.06, .08, 1.2), M("#3a3f4e", metal=.5), parent=D, bevel=0) for q in (-1.5, -.5, .5, 1.5)]; box((.16, -2.55, 3.0), (.14, .2, .5), M("#e0b04a", rough=.3, metal=.7), parent=D)
    PO = shop(TX - 14, 56, 90, "#b8cfe8", "POST OFFICE", "#2f4f8a", seed=4, door_c="#2f4f8a", size=.8, win=((-4.6, 1.2, -1.9, 5.4, 1),)); wanted(TX - 9.26, 59.4)
    shop(TX + 14, -28, -90, "#f0c8a0", "CAFE", "#7a3a2a", seed=5, awn="#7a3a2a"); shop(TX + 14, 0, -90, "#c8b0e0", "BOOKS", "#4a3068", seed=6); shop(TX + 14, 28, -90, "#a8d8b0", "TOYS", "#2f7a4a", seed=7, awn="#f2c14e"); shop(TX + 14, 56, -90, "#f2b8a8", "BAKERY", "#8a4a34", seed=8, awn="#d8a860")
    for k, (x, y) in enumerate([(TX - 15, -56), (TX + 15, -56), (TX - 15, 84), (TX + 15, 84), (TX - 15, 108), (TX + 15, 108)]): house(x, y, 90 if x < TX else -90, ("#f2b8a8", "#c8e6b0", "#f2e0a0", "#b9d7f2", "#e8d0f0", "#f0c0a0")[k], ("#8a3c3c", "#4a6a3a", "#6a4038", "#3c5a8a", "#6a4a8a", "#4a3a44")[k], seed=50 + k)
    # the cart corral in front of the store, and the row of carts
    box((TX - 7.4, -16.6, .08), (2.6, 5.6, .1), M("#e2dccc", var=.06), bevel=0); [cyl((TX - 7.4 + sx * 1.25, yy, 0), (TX - 7.4 + sx * 1.25, yy, 2.1), .08, .08, M("#2f6fd0", rough=.4), 8) for sx in (-1, 1) for yy in (-19.2, -14.0)]; [cyl((TX - 7.4 + sx * 1.25, -19.2, z), (TX - 7.4 + sx * 1.25, -14.0, z), .06, .06, M("#2f6fd0", rough=.4), 8) for sx in (-1, 1) for z in (1.1, 2.1)]
    sign("CARTS", (TX - 8.72, -16.6, 3.6), .5, 90, (2.4, .9), "#2f6fd0", "#ffffff", post=1.4)
    for i in range(3): C = F.empty("cart", (TX - 7.4, -14.9 - i * .75, .1)); link(C); C.rotation_euler = (0, 0, math.pi); cart_mesh(C)
    for i, c in enumerate(("#e8842a", "#6ab04c", "#d8483a")): box((TX - 8.3, -31.5 + i * 1.35, .55), (1.1, 1.2, 1.1), M("#a87a48"), bevel=.04); [blob((TX - 8.3 + random.uniform(-.3, .3), -31.5 + i * 1.35 + random.uniform(-.3, .3), 1.15 + random.uniform(0, .15)), .26, M(c, var=.15), i * 4 + k, None, .15, 1) for k in range(4)]
    # the pocket park between the bank and the jail: grass, trees, a bench, a hydrant
    for i, (x, y) in enumerate([(-13, 10), (-16, 16), (-12.5, 19.5), (9.4, 14.4), (-9.4, -42), (9.4, -14.2), (9.4, 42), (-9.2, 42.5), (9.4, 70), (-9.4, 72)]): tree(TX + x, y, random.uniform(.85, 1.15), ("#3f9a4a", "#4aa850", "#2f8a44")[i % 3], 20 + i, 5)
    bench(TX - 8.9, 12.5, 90); cyl((TX - 7.0, 17.4, 0), (TX - 7.0, 17.4, 1.3), .24, .2, M("#d8362e"), 10); blob((TX - 7.0, 17.4, 1.4), .26, M("#d8362e"), 1, None, .02, 2); [bush(TX + x, y, .9, i, "#4aa850") for i, (x, y) in enumerate([(-10.4, 8), (-10.6, 21), (-15, 13), (9.2, -8), (9.2, 8), (9.2, 22)])]
    for i in range(10): flower(TX - 10.6 + (i % 2) * .6, 9.5 + i * 1.05, ("#ff6a8a", "#ffffff", "#ffb03a", "#b07af0")[i % 4])
    for k in range(18): x = -8.5 + k; z = 9.4 - 1.2 * math.sin(math.pi * (k + .5) / 18); [mesh([(TX + x - .3, yy, z), (TX + x + .3, yy, z), (TX + x, yy + .02, z - .9)], [(0, 1, 2)], M(("#e05a3a", "#f2c14e", "#4aa3df", "#8fd36a")[k % 4])) for yy in (38, -40)]
    [cyl((TX + sx * 9, yy, 0), (TX + sx * 9, yy, 9.6), .14, .1, M("#2a2d38"), 8) for sx in (-1, 1) for yy in (38, -40)]
def wanted(x, y):  # the poster on the post office wall (faces +x): Milo, smiling
    E = F.empty("wanted", (x, y, 4.2)); link(E); E.rotation_euler = (0, 0, math.radians(90)); X["wanted"] = E; box((0, .12, 0), (3.3, .12, 4.9), M("#8a6a4a", var=.1), parent=E); box((0, .04, 0), (2.9, .08, 4.5), M("#f1e6c8", var=.05, rough=.8), parent=E, bevel=.02)
    text("WANTED", (0, -.03, 1.72), .56, M("#a8201c", var=.02), (90, 0, 0), ext=.02).parent = E; keep = cast.LOOK; cast.LOOK = {"trim": "#3a3648", **cast.CAST["vmilo"]}; f = cast.block_face("smile"); cast.LOOK = keep
    o = cast.obj("photo", [(-.78, -.045, -.72), (.78, -.045, -.72), (.78, -.045, .84), (-.78, -.045, .84)], [(0, 1, 2, 3)], [F.fogged(cast.mat("photo", img=f, rough=.8))], uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); link(o); o.parent = E; hm = M(cast.CAST["vmilo"]["hair"][1], var=.2)
    mesh([(-.9, -.06, .5), (-.84, -.06, 1.0), (-.5, -.06, 1.22), (0, -.06, 1.3), (.5, -.06, 1.24), (.86, -.06, 1.0), (.9, -.06, .5), (.7, -.06, .72), (.3, -.06, .62), (-.2, -.06, .74), (-.62, -.06, .64)], [(0, 1, 10), (1, 2, 10), (2, 9, 10), (2, 3, 9), (3, 8, 9), (3, 4, 8), (4, 7, 8), (4, 5, 7), (5, 6, 7)], hm, parent=E)
    box((0, -.01, .05), (1.72, .04, 1.72), M("#3a2a1a"), parent=E, bevel=0); text("MILO   #300", (0, -.03, -1.16), .3, M("#2a1a10", var=.02), (90, 0, 0), ext=.02).parent = E; text("REWARD: 1 COOKIE", (0, -.03, -1.72), .2, M("#a8201c", var=.02), (90, 0, 0), ext=.02).parent = E
def build_school():
    F.CUR[0] = "school"; random.seed(21); outdoors(SX, 0, 3); BR = M("#cf6a4e", kind="brick", var=.08); T = TRIM(); GL = M("#6fa8d8", rough=.15, var=.05)
    box((SX, -10, .03), (6.4, 26, .06), M("#e2dccc", var=.08), bevel=0); box((SX, 18, 7.5), (40, 12, 15), BR, bevel=0); box((SX, 18, 15.2), (41, 13, .6), T); box((SX, 11.9, 6.9), (40.2, .3, .4), T)
    for i in range(8):
        x = SX - 17.2 + i * 4.9
        if abs(x - SX) < 4: continue
        for z in (3.6, 10.4): box((x, 11.95, z), (2.6, .2, 3.4), GL, bevel=0); box((x, 11.9, z), (3.0, .16, 3.8), T); box((x, 11.84, z), (2.6, .2, 3.4), GL, bevel=0); box((x, 11.8, z), (.12, .2, 3.4), T, bevel=0); box((x, 11.8, z), (2.6, .2, .12), T, bevel=0)
    box((SX, 11.85, 3.5), (5.6, .4, 7.0), T); [box((SX + sx * 1.22, 11.7, 3.2), (2.3, .2, 6.2), M("#2f6fd0", rough=.5, var=.08)) for sx in (-1, 1)]; [box((SX + sx * 1.22, 11.58, 4.6), (1.3, .1, 1.6), GL, bevel=0) for sx in (-1, 1)]; [box((SX + sx * .3, 11.5, 3.0), (.12, .2, .8), M("#e0b04a", rough=.3, metal=.7)) for sx in (-1, 1)]
    for i, (y, h) in enumerate(((10.4, .9), (8.9, .6), (7.9, .3))): box((SX, y + (.4 if i == 0 else 0), h / 2), (9, 2.6 if i == 0 else 1.0, h), M("#d9d2c4", var=.06), bevel=.03)
    sign("SCHOOL", (SX, 11.7, 9.0), 1.3, 0, (8.6, 2.1), "#f4efe2", "#27407a"); cyl((SX, 11.75, 12.6), (SX, 11.6, 12.6), 1.1, 1.1, T, 28); cyl((SX, 11.6, 12.6), (SX, 11.55, 12.6), .95, .95, M("#fffdf4"), 28); box((SX, 11.5, 12.9), (.08, .06, .7), M("#1c1a22"), bevel=0); box((SX + .22, 11.5, 12.6), (.5, .06, .08), M("#1c1a22"), bevel=0)
    cyl((SX + 9, 3, 0), (SX + 9, 3, 13), .12, .09, M("#d0d4dc", metal=.5, rough=.3), 8); mesh([(SX + 9, 3, 12.8), (SX + 12.4, 3, 12.0), (SX + 9, 3, 11.2)], [(0, 1, 2)], M("#f2a03a", var=.08))
    # the garden (left front): three beds of flowers, a little sign; the tap is on the school wall
    for j, y in enumerate((.4, 2.9, 5.4)):
        box((SX - 11.5, y, .16), (11, 1.7, .32), M("#7a5236", var=.15), bevel=.06)
        for i in range(10): flower(SX - 16.4 + i * 1.09 + (j % 2) * .3, y, ("#ff6a8a", "#ffffff", "#ffb03a", "#b07af0", "#ff5a4a")[(i + j) % 5], .3, 1.0 + .15 * ((i * 3 + j) % 3))
    sign("GARDEN", (SX - 11.5, -1.5, 1.9), .42, 0, (2.9, .9), "#f4efe2", "#3a6a3a", post=1.5); box((SX - 5.2, 11.8, 2.2), (.3, .3, .5), M("#9aa0aa", metal=.6, rough=.3)); cyl((SX - 5.2, 11.6, 2.2), (SX - 5.2, 11.3, 2.0), .1, .08, M("#9aa0aa", metal=.6, rough=.3), 8); box((SX - 5.2, 11.6, 2.6), (.5, .1, .1), M("#d8362e"))
    fence(SX - 19, SX - 17.2, -1.6); fence(SX - 5.6, SX - 4.0, -1.6)
    # the gym (right)
    box((SX + 31, 17, 6.5), (20, 14, 13), M("#e8d8a8", kind="siding", var=.08), bevel=0); box((SX + 31, 17, 13.2), (21, 15, .5), M("#5a6070")); box((SX + 31, 9.96, 3.3), (5.4, .1, 6.6), M("#101018"), bevel=0); box((SX + 31, 9.9, 6.75), (6.0, .3, .3), T); [box((SX + 31 + sx * 2.85, 9.9, 3.3), (.3, .3, 6.6), T) for sx in (-1, 1)]
    [box((SX + 31 + sx * 3.9, 8.9, 3.2), (.2, 2.4, 6.2), M("#2f6fd0", rough=.5, var=.08), rot=math.radians(sx * 18)) for sx in (-1, 1)]; sign("GYM", (SX + 31, 9.8, 8.8), 1.5, 0, (6.0, 2.3), "#f4efe2", "#a8201c")
    for i, (x, y) in enumerate([(-24, 4), (-27, 14), (15, 2), (19.5, 8.5), (44, 5), (-36, -4), (50, 16)]): tree(SX + x, y, random.uniform(.9, 1.3), ("#3f9a4a", "#4aa850", "#2f8a44")[i % 3], 40 + i, 5 + i % 2)
    [bush(SX + x, y, random.uniform(.8, 1.1), i) for i, (x, y) in enumerate([(-19.5, 10.6), (-3.6, 10.8), (4.2, 10.8), (12, 10.8), (18, 10.6), (22.4, 8.6), (39.6, 8.6)])]
    # the flood: one big sheet of water whose height the shots set; things that float ride on it
    Wt = F.empty("water", (SX, 0, -6)); link(Wt); X["water"] = Wt; m = bpy.data.materials.new("water"); m.use_nodes = True; m.surface_render_method = "BLENDED"; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = cast.lin("#3fa8f0"); b.inputs["Roughness"].default_value = .12; b.inputs["Alpha"].default_value = .8; b.inputs["Emission Color"].default_value = cast.lin("#3fa8f0"); b.inputs["Emission Strength"].default_value = .25
    o = mesh([(-90, -70, 0), (90, -70, 0), (90, 12, 0), (-90, 12, 0)], [(0, 1, 2, 3)], m, parent=Wt); o.visible_shadow = False
    for i, (x, y) in enumerate([(29.5, 6), (33, 4.4), (31, 2), (27.6, 3.2), (34.6, 7.4), (-9, -4), (2, -3)]): s_ = _sphere((x, y, .18), .52 if i < 5 else .4, M("#e8782a" if i < 5 else "#f2d23a", rough=.5, var=.06), 16); link(s_); s_.parent = Wt
    d = F.empty("duck", (-4.5, -5.5, .1)); link(d); d.parent = Wt; dy = M("#ffd23a", var=.05, rough=.5); blob((0, 0, .2), (.42, .5, .3), dy, 1, d, .05, 2); blob((0, -.32, .62), .26, dy, 2, d, .04, 2); box((0, -.6, .58), (.2, .2, .08), M("#f2882a"), parent=d, bevel=.03)
def build_bed():
    F.CUR[0] = "bed"; W = M("#bfe3ea", var=.04, scale=.3); T = TRIM(); WD = M("#b9824e", kind="siding", var=.1); quad(BX - 14, -20, BX + 14, 9, M("#d9a86c", var=.1, scale=.6, kind="siding"), -.02)
    box((BX, 8.3, 9), (30, .6, 18), W, bevel=0); box((BX, 7.95, .5), (30, .2, 1.0), T); [box((BX + s * 11.3, -6, 9), (.6, 30, 18), W, bevel=0) for s in (-1, 1)]
    bpy.ops.mesh.primitive_cylinder_add(radius=4.2, depth=.06, vertices=40, location=(BX + 1.5, -3.6, .03)); o = bpy.context.object; link(o); o.data.materials.append(M("#3f7fd0", var=.12, rough=.95)); bpy.ops.mesh.primitive_cylinder_add(radius=3.2, depth=.07, vertices=40, location=(BX + 1.5, -3.6, .035)); o = bpy.context.object; link(o); o.data.materials.append(M("#f4efe4", var=.08, rough=.95))
    # the bed: head against the back wall, feet toward the camera
    box((BX, 3.3, .7), (4.8, 8.6, 1.0), WD); box((BX, 7.5, 2.4), (5.0, .5, 4.4), WD, bevel=.15); box((BX, -1.0, 1.3), (5.0, .4, 2.2), WD, bevel=.12); box((BX, 3.3, 1.5), (4.4, 8.0, .7), M("#fbf7ee", var=.03), bevel=.2); box((BX, 6.2, 2.05), (3.4, 1.7, .5), M("#ffffff", var=.03), bevel=.22)
    X["blanket"] = box((BX, 2.0, 2.25), (4.7, 5.6, 1.25), M("#e8584a", var=.08, rough=.9), bevel=.3); [box((BX, 2.0 + q * 1.6, 2.88), (4.72, .34, .02), M("#fbf2dc"), bevel=0) for q in (-1, 0, 1)]; box((BX, 4.75, 2.6), (4.72, .5, .5), M("#fbf2dc", var=.04), bevel=.2)
    # window (its sky panel changes with the mood), curtains, a hero poster, a shelf, a nightstand with a lamp
    X["winsky"] = box((BX - 6.6, 8.0, 8.2), (4.4, .1, 5.0), M("#9fd4ff", emit=1.2, fogon=False), bevel=0); [box((BX - 6.6 + q * 2.3, 7.9, 8.2), (.24, .3, 5.4), T) for q in (-1, 0, 1)]; [box((BX - 6.6, 7.9, 8.2 + q * 2.6), (4.9, .3, .24), T) for q in (-1, 0, 1)]; [box((BX - 6.6 + q * 2.9, 7.75, 8.0), (1.1, .14, 6.2), M("#f2c14e", var=.12), bevel=.05) for q in (-1, 1)]; box((BX - 6.6, 7.7, 11.2), (7.4, .2, .3), WD)
    E = F.empty("poster", (BX + 6.4, 7.95, 8.6)); link(E); X["poster"] = E;  # a shot where his number would half hide it can lift it away (X["poster"].location.z = 60); it comes back every frame
    box((0, 0, 0), (3.6, .06, 5.0), M("#2f6fd0", var=.06), parent=E, bevel=0); box((0, -.02, 0), (3.2, .06, 4.6), M("#8fc8ff", var=.05), parent=E, bevel=0)
    box((0, -.06, .1), (1.2, .06, 1.5), M("#f4f6fa"), parent=E, bevel=.05); box((0, -.06, 1.25), (.8, .06, .8), M("#e8b890"), parent=E, bevel=.1); box((0, -.07, 1.62), (.86, .06, .3), M("#d0a040"), parent=E, bevel=.05); mesh([(-.6, -.05, .8), (.6, -.05, .8), (1.1, -.05, -1.3), (-1.1, -.05, -1.3)], [(0, 1, 2, 3)], M("#2f6fd0"), parent=E); [box((sx * .35, -.06, -1.1), (.5, .06, 1.2), M("#2f6fd0"), parent=E, bevel=.04) for sx in (-1, 1)]
    text("CAPTAIN BRIGHT", (0, -.08, -1.98), .3, M("#14306e", var=.02), (90, 0, 0), ext=.02).parent = E; mesh([(.0 + .22 * (1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5), -.1, .25 + .22 * (1 if k % 2 == 0 else .42) * math.cos(k * math.pi / 5)) for k in range(10)], [tuple(range(10))], M("#f2c14e"), parent=E)
    box((BX + 6.4, 7.6, 4.6), (4.0, 1.0, .16), WD); cyl((BX + 5.4, 7.5, 4.68), (BX + 5.4, 7.5, 4.9), .34, .28, M("#e8b84a", rough=.3, metal=.7), 14); cyl((BX + 5.4, 7.5, 4.9), (BX + 5.4, 7.5, 5.3), .08, .08, M("#e8b84a", rough=.3, metal=.7), 8); blob((BX + 5.4, 7.5, 5.52), (.3, .3, .26), M("#e8b84a", rough=.3, metal=.7), 1, None, .02, 2); sign("NICEST KID", (BX + 5.4, 7.14, 4.42), .12, 0, (1.3, .26), "#f4efe2", "#2a1a10")
    [box((BX + 6.6 + k * .36, 7.5, 5.14 + (k % 2) * .06), (.3, .7, .9 + (k % 2) * .12), M(("#d8483a", "#3f7fd0", "#8fd36a", "#f2c14e")[k], var=.08)) for k in range(4)]
    box((BX - 3.9, 6.8, 1.3), (1.9, 1.8, 2.6), WD); cyl((BX - 3.9, 6.8, 2.6), (BX - 3.9, 6.8, 3.5), .12, .1, M("#e8e2d2"), 8); cyl((BX - 3.9, 6.8, 3.4), (BX - 3.9, 6.8, 4.3), .7, .4, M("#ffe9a8", emit=.9, fogon=False), 16)
    box((BX + 8.6, 2.0, 2.2), (3.2, 2.2, .2), WD); [box((BX + 8.6 + sx * 1.4, 2.0 + sy * .9, 1.1), (.2, .2, 2.2), WD) for sx in (-1, 1) for sy in (-1, 1)]; C = F.empty("toycart", (BX + 8.4, 2.0, 2.3)); link(C); C.scale = (.42,) * 3; C.rotation_euler = (0, 0, .5); cart_mesh(C, "#d0d4dc")
def build_corr():
    F.CUR[0] = "corr"; W = M("#cfe8dc", var=.04, scale=.3); T = TRIM(); quad(CX - 44, -40, CX + 44, 6, checker("#f1ead8", "#c9b894", .42), -.02); box((CX, 5.3, 10), (90, .6, 20), W, bevel=0); box((CX - 30.3, -10, 10), (.6, 60, 20), W, bevel=0); box((CX + 34.3, -10, 10), (.6, 60, 20), W, bevel=0)
    DOOR = CX - 12.0; r = random.Random(3)
    for i in range(34):
        x = CX - 28.5 + i * 1.62
        if abs(x - DOOR) < 3.2: continue
        c = ("#3f7fd0", "#4a8ad8", "#3672bd")[i % 3]; box((x, 4.5, 3.3), (1.52, 1.2, 6.6), M(c, rough=.45, var=.05), bevel=.04); [box((x, 3.88, 5.6 - k * .22), (.9, .04, .08), M("#22386a"), bevel=0) for k in range(3)]; box((x + .5, 3.86, 3.4), (.1, .08, .5), M("#d0d4dc", metal=.6, rough=.3)); box((x, 3.88, 1.0), (.9, .04, .08), M("#22386a"), bevel=0)
    box((CX, 4.5, 6.75), (90, 1.3, .3), M("#27407a", var=.05)); box((CX, 4.92, .2), (90, .2, .4), M("#27407a"))
    # the classroom door (the one people say sorry to): frame, a window, a handle, and a bandaid Milo put on it
    box((DOOR, 4.95, 3.5), (3.8, .5, 7.0), T); box((DOOR, 4.72, 3.3), (3.1, .2, 6.6), M("#e8a23a", rough=.5, var=.1)); box((DOOR, 4.6, 4.9), (1.5, .1, 1.7), M("#9fd4ff", emit=.6, fogon=False), bevel=0); box((DOOR + 1.15, 4.52, 3.1), (.2, .3, .2), M("#e0e4ea", metal=.7, rough=.3)); X["doorx"] = DOOR
    box((DOOR - .7, 4.6, 2.5), (.8, .04, .28), M("#f0c49c"), rot=(0, math.radians(22), 0), bevel=.02); box((DOOR - .7, 4.58, 2.5), (.26, .04, .2), M("#fbe6cc"), rot=(0, math.radians(22), 0), bevel=.02); sign("ROOM 10", (DOOR, 4.7, 7.5), .36, 0, (2.6, .8), "#27407a", "#ffffff")
    sign("BE KIND", (CX - 1.5, 4.9, 9.6), 1.0, 0, (7.4, 2.0), "#fff6dc", "#d8483a"); [blob((CX - 1.5 + sx * 4.4, 4.85, 9.6), (.5, .12, .5), M("#f2c14e"), 3, None, .05, 2) for sx in (-1, 1)]
    for i, x in enumerate((-22, 8, 16, 24)): box((CX + x, 4.94, 9.4), (2.6, .08, 3.2), M(("#ffd9a0", "#c8e6ff", "#d8f0c0", "#ffd0d8")[i], var=.05), bevel=0); blob((CX + x, 4.88, 9.6), (.7, .08, .7), M(("#f2a03a", "#3f7fd0", "#5ab860", "#d8483a")[i]), i, None, .2, 2)
    cyl((CX + 7, 4.9, 12.6), (CX + 7, 4.75, 12.6), .9, .9, M("#fffdf4"), 24); box((CX + 7, 4.7, 12.9), (.08, .06, .6), M("#1c1a22"), bevel=0)
    # the double doors at the left end (daylight behind the glass), a bin, a wet-floor sign left over from Wednesday
    box((CX - 29.9, -4, 3.6), (.3, 6.4, 7.2), T); [box((CX - 29.75, -4 + sy * 1.45, 3.3), (.2, 2.7, 6.4), M("#2f6fd0", rough=.5, var=.08)) for sy in (-1, 1)]; [box((CX - 29.62, -4 + sy * 1.45, 4.6), (.1, 1.7, 2.2), M("#eaf6ff", emit=1.2, fogon=False), bevel=0) for sy in (-1, 1)]
    cyl((CX + 4.4, 3.2, 0), (CX + 4.4, 3.2, 2.2), .7, .8, M("#6a7184", rough=.5, var=.06), 16); X["bin"] = (CX + 4.4, 3.2)
    E = F.empty("wet", (CX + 10.2, -.9, 0)); link(E); E.rotation_euler = (0, 0, math.radians(-40)); ym = M("#f2c81e", rough=.5, var=.04); [mesh([(-.7, sy * .6, 0), (.7, sy * .6, 0), (.5, sy * .05, 2.2), (-.5, sy * .05, 2.2)], [(0, 1, 2, 3)], ym, parent=E) for sy in (-1, 1)]; text("WET FLOOR", (0, -.36, 1.2), .17, M("#1c1a22", var=.02), (74, 0, 0), ext=.01).parent = E
    for i, x in enumerate((-40, -20, 0, 20, 40)): box((CX + x, 0, 19.5), (6, 1.4, .2), M("#ffffff", emit=1.0, fogon=False))
def build_lunch():
    F.CUR[0] = "lunch"; W = M("#f6e3b4", var=.04, scale=.3); T = TRIM(); ST = M("#c9ced8", metal=.5, rough=.3, var=.04); quad(LX - 44, -40, LX + 44, 12, checker("#f3ecdc", "#bfe0d8", .4), -.02); box((LX, 11.3, 10), (90, .6, 20), W, bevel=0); [box((LX + s * 36, -10, 10), (.6, 60, 20), W, bevel=0) for s in (-1, 1)]; box((LX, 10.95, 1.6), (90, .2, 3.2), M("#4aa392", var=.05), bevel=0)
    # the serving counter along the back wall: the line forms in front of it (its head is at the left)
    box((LX - 4, 8.2, 1.5), (26, 2.2, 3.0), M("#4aa392", var=.06)); box((LX - 4, 8.0, 3.08), (26.4, 2.8, .16), ST); box((LX - 4, 6.75, 2.6), (26.4, .1, .1), ST, bevel=0); [cyl((LX - 16.8 + k * 6.4, 6.75, 2.6), (LX - 16.8 + k * 6.4, 6.9, 3.1), .05, .05, ST, 6) for k in range(5)]
    for k, c in enumerate(("#e8782a", "#f2d23a", "#8fd36a", "#d8483a", "#f4efe4", "#b07af0")): box((LX - 13 + k * 3.4, 8.3, 3.3), (2.2, 1.4, .3), ST, bevel=.05); [blob((LX - 13 + k * 3.4 + q * .5, 8.3, 3.5), (.4, .4, .22), M(c, var=.15), k * 3 + q, None, .2, 1) for q in (-1, 0, 1)]
    box((LX - 4, 8.2, 5.6), (26.4, 2.0, .12), M("#dff2ff", rough=.1), bevel=0); [box((LX - 17 + k * 6.5, 8.2, 4.4), (.12, .12, 2.5), ST, bevel=0) for k in range(5)]
    sign("LUNCH", (LX - 9, 10.8, 12.4), 1.5, 0, (9.6, 2.5), "#d8483a", "#fff6dc"); E = F.empty("menu", (LX + 14.5, 10.9, 8.6)); link(E); box((0, 0, 0), (7.0, .2, 5.6), M("#27332c", var=.05), parent=E); box((0, .04, 0), (7.5, .2, 6.1), M("#9a6a3c", var=.1), parent=E)
    for i, (s, z, c) in enumerate((("TODAY", 1.9, "#fff6dc"), ("PIZZA", .7, "#ffd84a"), ("GRAAAPE JUICE", -.5, "#d8b0ff"), ("NO GLUE", -1.7, "#ff9a8a"))): text(s, (0, -.14, z), .62 if i < 2 else .5, M(c, emit=.8, fogon=False), (90, 0, 0), ext=.02).parent = E
    for s in (-1, 1): box((LX + s * 27, 10.9, 9), (8, .2, 7), M("#bfe6ff", emit=1.1, fogon=False), bevel=0); box((LX + s * 27, 10.8, 9), (.24, .3, 7), T); box((LX + s * 27, 10.8, 9), (8.4, .3, .24), T); [box((LX + s * 27 + q * 4.1, 10.8, 9), (.24, .3, 7.4), T) for q in (-1, 1)]; [box((LX + s * 27, 10.8, 9 + q * 3.6), (8.4, .3, .24), T) for q in (-1, 1)]
    cyl((LX - 22, 6.2, 0), (LX - 22, 6.2, 3.4), .5, .5, ST, 14); box((LX - 22, 6.2, 3.5), (1.6, 1.6, .16), ST); [box((LX - 22, 6.2, 3.62 + k * .09), (1.3, 1.0, .07), M(("#e8782a", "#3f7fd0", "#8fd36a")[k % 3], var=.05), bevel=.02) for k in range(6)]  # the stack of trays where the line starts
    # tables with benches: TABLES[i] = (x, y); kids sit on the far bench (y + 1.9) and face the camera
    X["tables"] = [(LX - 9, -4), (LX + 9, -4), (LX - 9, -14), (LX + 9, -14)]
    for x, y in X["tables"]: box((x, y, 2.45), (13, 2.6, .2), M("#f4efe4", var=.04), bevel=.06); [box((x + sx * 5.6, y, 1.2), (.3, 2.0, 2.4), ST) for sx in (-1, 1)]; [box((x, y + sy * 1.9, 1.3), (13, 1.1, .18), M("#3f7fd0", var=.06), bevel=.05) for sy in (-1, 1)]; [box((x + sx * 5.6, y + sy * 1.9, .65), (.24, .9, 1.3), ST) for sx in (-1, 1) for sy in (-1, 1)]
    cyl((LX + 21, 6.6, 0), (LX + 21, 6.6, 2.4), .8, .9, M("#6a7184", rough=.5, var=.06), 16); balloons(LX + 30, 7, ("#f2c14e", "#4aa3df"), 5, 6)
SETS = dict(hall=build_hall, home=build_home, town=build_town, school=build_school, bed=build_bed, corr=build_corr, lunch=build_lunch)
# ================================================================= props: each lives in its own collection, parked under the floor until a shot calls use(name)
def build_props():
    def col(n):
        F.CUR[0] = n; e = F.empty(n, (0, 0, -60)); link(e); X[n] = e; return e
    e = col("cart"); cart_mesh(e)
    e = col("podium"); [box((x, 0, h / 2), (3.5, 3.2, h), M(c, rough=.35, metal=.4, var=.05), parent=e, bevel=.08) for x, h, c in ((0, 2.2, "#e8b84a"), (-3.6, 1.5, "#c9ced8"), (3.6, 1.0, "#c98a50"))]; [setattr(text(n, (x, -1.66, h * .5), .9, M("#1c1a22", var=.02), (90, 0, 0)), "parent", e) for n, x, h in (("1", 0, 2.2), ("2", -3.6, 1.5), ("3", 3.6, 1.0))]
    e = col("bag"); blob((0, 0, .62), (.72, .62, .68), M("#c9a86a", var=.12, rough=.9), 3, e, .12, 2); cyl((0, 0, 1.15), (0, 0, 1.45), .26, .36, M("#c9a86a", var=.12), 10, e); cyl((0, 0, 1.14), (0, 0, 1.22), .3, .3, M("#7a5a3c"), 10, e); [setattr(text("$", (0, sy * .64, .62), .72, M("#2f7a3c", var=.02), (90, 0, 0 if sy < 0 else 180), ext=.03), "parent", e) for sy in (-1, 1)]; [box((sx * .16, .05, 1.52), (.28, .05, .44), M("#5ab860", var=.1), rot=(0, math.radians(sx * 20), 0), parent=e, bevel=0) for sx in (-1, 0, 1)]
    e = col("pack"); box((0, 0, .7), (1.2, .62, 1.4), M("#d8483a", var=.08), parent=e, bevel=.16); box((0, -.34, .46), (.84, .14, .6), M("#b8362e", var=.06), parent=e, bevel=.06); box((0, -.42, .62), (.2, .04, .08), M("#f2c14e"), parent=e, bevel=0); [box((sx * .4, .34, .76), (.16, .08, 1.1), M("#27407a"), parent=e, bevel=.03) for sx in (-1, 1)]; cyl((-.2, 0, 1.4), (.2, 0, 1.4), .05, .05, M("#27407a"), 6, e)
    e = col("glue"); cyl((0, 0, 0), (0, 0, .62), .2, .17, M("#fbfbf6", rough=.4, var=.02), 12, e); cyl((0, 0, .62), (0, 0, .9), .09, .04, M("#f2882a", rough=.4), 10, e); box((0, -.19, .32), (.3, .04, .26), M("#3f7fd0"), parent=e, bevel=.02); text("GLUE", (0, -.22, .32), .09, M("#ffffff", emit=.6, fogon=False), (90, 0, 0), ext=.005).parent = e
    e = col("kit"); k = M("#2a2233", var=.06); box((0, 0, .08), (2.2, 1.5, .16), k, parent=e); [box((sx * 1.06, 0, .55), (.1, 1.5, 1.1), k, parent=e) for sx in (-1, 1)]; [box((0, sy * .72, .55), (2.2, .1, 1.1), k, parent=e) for sy in (-1, 1)]; box((0, 1.25, 1.35), (2.2, .1, 1.3), k, rot=(math.radians(-35), 0, 0), parent=e); blob((-.35, 0, .7), (.6, .55, .4), M("#15131b", var=.1, rough=.95), 2, e, .2, 2); box((.55, .1, .85), (.7, .16, 1.0), M("#6a3a9a", var=.06), rot=(0, math.radians(14), 0), parent=e); text("WELCOME KIT", (0, -.79, .55), .2, X["ink"]["red"], (90, 0, 0), ext=.01).parent = e
    e = col("book"); box((0, 0, 0), (1.0, .16, 1.34), M("#6a3a9a", var=.06, rough=.6), parent=e, bevel=.03); box((.02, 0, 0), (.98, .12, 1.28), M("#f4efe2"), parent=e, bevel=0); box((0, -.07, 0), (1.0, .03, 1.34), M("#6a3a9a", var=.06, rough=.6), parent=e, bevel=.02)
    for s, z, q in (("EVIL", .46, .2), ("LAUGHS", .22, .17), ("FOR BEGINNERS", .02, .1)): text(s, (0, -.09, z), q, M("#ffd84a", emit=.9, fogon=False), (90, 0, 0), ext=.008).parent = e
    text("HA  HA  HA", (0, -.09, -.36), .12, M("#ff7a6a", emit=.8, fogon=False), (90, 0, 0), ext=.006).parent = e
    e = col("card"); box((0, 0, 0), (1.5, .03, .96), M("#fbf4e2", var=.02, rough=.7), parent=e, bevel=.01); box((0, -.012, 0), (1.4, .02, .86), M("#1c1a22"), parent=e, bevel=0); box((0, -.02, 0), (1.36, .02, .82), M("#fbf4e2", var=.02), parent=e, bevel=0)
    for s, z, q, c in (("WELCOME TO EVIL", .24, .12, "#b8201c"), ("MEETINGS ARE", -.04, .098, "#1c1a22"), ("ON TUESDAYS", -.24, .098, "#1c1a22")): text(s, (0, -.034, z), q, M(c, var=.02), (90, 0, 0), ext=.004).parent = e
    e = col("paper"); box((0, 0, 0), (1.0, .02, 1.3), M("#ffffff", var=.02, rough=.8), parent=e, bevel=0); text("A", (.12, -.02, .16), .62, M("#e0241c", emit=.5, fogon=False), (90, 0, 0), ext=.006).parent = e; [box((-.12, -.014, -.3 - k * .13), (.6, .01, .03), M("#b8bcc4"), parent=e, bevel=0) for k in range(3)]
    e = col("sandwich"); [box((0, 0, z), (.62, .62, h), M(c, var=.1), parent=e, bevel=.04) for z, h, c in ((.06, .12, "#e8c88a"), (.16, .06, "#6ab04c"), (.21, .05, "#e86a5a"), (.3, .12, "#e8c88a"))]
    e = col("tray"); box((0, 0, 0), (1.5, 1.0, .07), M("#e8782a", var=.05), parent=e, bevel=.03); blob((-.3, 0, .16), (.3, .3, .14), M("#f2d23a", var=.1), 1, e, .1, 1); cyl((.4, .1, .04), (.4, .1, .4), .14, .16, M("#f4f6fa"), 10, e)
    e = col("can"); cyl((0, 0, 0), (0, 0, .8), .5, .62, M("#3f9a8a", rough=.4, var=.05), 14, e); cyl((.0, -.6, .5), (.0, -1.5, .9), .08, .06, M("#3f9a8a", rough=.4), 8, e); blob((0, -1.58, .92), (.2, .1, .2), M("#3f9a8a", rough=.4), 1, e, .02, 1)
    e = col("nozzle"); cyl((0, 0, 0), (0, -.6, 0), .12, .09, M("#e8b84a", rough=.3, metal=.6), 10, e); cyl((0, .0, 0), (0, .3, 0), .1, .1, M("#3f8a3c"), 8, e)
    e = col("splash"); wm = M("#e6f6ff", emit=1.3, fogon=False); [blob((math.cos(k * 1.3) * (.5 + k * .16), math.sin(k * 2.1) * (.4 + k * .1), .3 + (k % 4) * .34), (.16 + .04 * (k % 3),) * 3, wm, k, e, .2, 2) for k in range(12)]
    e = col("lily"); cyl((0, 0, 0), (0, 0, .06), .55, .55, M("#3f9a4a", var=.1), 16, e); blob((.1, 0, .16), (.2, .2, .14), M("#ff8ab0", var=.1), 2, e, .2, 1)
    e = col("drips"); [blob((math.cos(k * 2.4) * .9, math.sin(k * 2.4) * .5, -k * .1), (.07, .07, .13), M("#9fdcff", emit=.5, fogon=False), k, e, .05, 1) for k in range(7)]
    e = col("dog"); m = M("#c08a56", var=.12); wh = M("#f4e8d0", var=.06); blob((0, 0, .62), (.52, .8, .44), m, 3, e, .1, 2); blob((0, -.86, 1.06), (.42, .42, .4), m, 23, e, .08, 2); blob((0, -1.22, .98), (.22, .22, .18), wh, 5, e, .05, 2); box((0, -1.42, 1.04), (.14, .08, .1), M("#1a1a1f"), parent=e, bevel=.03)
    [box((sx * .17, -1.2, 1.2), (.09, .05, .11), M("#1a1a1f"), parent=e, bevel=.02) for sx in (-1, 1)]; [box((sx * .36, -.78, 1.36), (.18, .14, .44), M("#8a5a34", var=.1), rot=(0, math.radians(sx * 28), 0), parent=e, bevel=.05) for sx in (-1, 1)]; [box((sx * .28, sy, .2), (.2, .2, .4), m, parent=e, bevel=.05) for sx in (-1, 1) for sy in (-.5, .5)]
    X["dogtail"] = cyl((0, .7, .8), (0, 1.1, 1.4), .08, .05, m, 6, e); cm = M("#d8362e", var=.06, rough=.8); mesh([(-.4, -.5, 1.08), (.4, -.5, 1.08), (.62, .85, .72), (-.62, .85, .72), (0, .2, 1.14)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], cm, parent=e); box((0, -.55, 1.0), (.9, .16, .14), cm, parent=e, bevel=.04)
    mesh([(.0 + .2 * (1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5), .3 - .2 * (1 if k % 2 == 0 else .42) * math.cos(k * math.pi / 5), 1.05 - .09 * (.3 - .2 * math.cos(k * math.pi / 5))) for k in range(10)], [tuple(range(10))], M("#f2c14e", emit=.3, fogon=False), parent=e)
    # the gray cat with the bandaid (series regular), and its cape that says HENCHMAN
    e = col("cat"); c_ = F.cat(0, 0, 0, 0); c_.parent = e
    for o in list(c_.children):  # his tail stood straight up in front of the word on the cape: lay it low, out to the side under the hem
        if o.type == "MESH" and max(v.co.z for v in o.data.vertices) > 1.25 and min(v.co.y for v in o.data.vertices) > .5: bpy.data.objects.remove(o); cyl((.1, .7, .2), (.8, 1.3, .13), .09, .06, M("#6c707b"), parent=c_)
    e = col("catcape"); cm = M("#d8362e", var=.06, rough=.8)
    # the cape lies flat over his back (clear of it: his back is .72 high), then falls behind him; the word is on the flat part, read from behind and above
    mesh([(-.4, -.14, .80), (.4, -.14, .80), (.6, .84, .775), (-.6, .84, .775), (.68, 1.14, .34), (-.68, 1.14, .34), (-.56, -.1, .46), (-.78, .9, .36), (.56, -.1, .46), (.78, .9, .36)], [(0, 1, 2, 3), (3, 2, 4, 5), (0, 3, 7, 6), (1, 8, 9, 2), (3, 5, 7), (2, 9, 4)], cm, parent=e); box((0, -.16, .76), (.7, .12, .1), cm, parent=e, bevel=.03); box((0, -.24, .64), (.14, .08, .12), M("#f2c14e", rough=.3, metal=.6), parent=e, bevel=.02)
    text("HENCHMAN", (0, .38, .796), .15, M("#fff6dc", emit=.9, fogon=False), (1.5, 0, 180), ext=.004).parent = e
    F.CUR[0] = None
# ================================================================= the film runner: moods, acting, camera, the frame loop
MOOD = {"hall": dict(hor="#e8eef8", top="#b9c8e4", amb=1.0, sun=("#fff4e2", 2.5, (.28, .55, -.79)), fog=("#e8eef8", 90, 420, .18), key=("#fff4e6", .8), rim=("#ffd8c8", .6)),
 "day": dict(hor="#cfe9fb", top="#3f93ea", amb=.95, sun=("#fff1d6", 3.3, (.3, .55, -.78)), fog=("#d6eaf6", 70, 340, .45), key=("#fff2dc", .5), rim=("#eaf2ff", .6)),
 "town": dict(hor="#cfe9fb", top="#3f93ea", amb=.95, sun=("#fff1d6", 3.3, (-.55, .3, -.78)), fog=("#d6eaf6", 70, 340, .45), key=("#fff2dc", .5), rim=("#eaf2ff", .6)),
 "room": dict(hor="#d4e8ee", top="#a8cfe0", amb=1.0, sun=("#fff1d6", 2.5, (.3, .5, -.81)), fog=("#d4e8ee", 90, 400, .15), key=("#fff2dc", .7), rim=("#eaf2ff", .5), win="#9fd4ff"),
 "dusk": dict(hor="#f6c9a0", top="#d08a70", amb=.85, sun=("#ffb070", 2.3, (.5, .4, -.6)), fog=("#f0c0a0", 90, 400, .15), key=("#ffe0c0", .7), rim=("#ffb080", .6), win="#ffb070"),
 "night": dict(hor="#3a4a8a", top="#1a2450", amb=.75, sun=("#9db4ff", 1.3, (.3, .5, -.81)), fog=("#33437f", 90, 400, .15), key=("#cfdcff", .7), rim=("#ff6a5a", .9), win="#26386e"),
 "corr": dict(hor="#f4ecd8", top="#e0d2b0", amb=1.0, sun=("#fff4e2", 2.5, (.28, .55, -.79)), fog=("#f4ecd8", 90, 420, .15), key=("#fff4e6", .8), rim=("#ffe8c8", .5)),
 "lunch": dict(hor="#f6ead0", top="#e4d4a8", amb=1.0, sun=("#fff4e2", 2.5, (-.25, .55, -.8)), fog=("#f6ead0", 90, 420, .15), key=("#fff4e6", .8), rim=("#e8f4ff", .5))}
SETMOOD = dict(hall="hall", home="day", town="town", school="day", bed="room", corr="corr", lunch="lunch")
def shot(name, t0, set="hall", mood=None): return lambda f: SHOTS.append(dict(name=name, t0=t0, set=set, mood=mood or SETMOOD[set], f=f)) or f
def _mix(a, b, k):
    if isinstance(a, str): return tuple(x + (y - x) * k for x, y in zip(cast.lin(a), cast.lin(b)))
    if isinstance(a, tuple): return tuple(_mix(x, y, k) for x, y in zip(a, b))
    return a + (b - a) * k
def mood(m, m2=None, k=0.0):
    a, b = MOOD[m], MOOD[m2 or m]; g = lambda key: _mix(a[key], b[key], k); L = lambda c: c if isinstance(c, tuple) else cast.lin(c); F.FOG.nodes["em"].inputs[0].default_value = L(g("fog")[0]); q = F.FOG.nodes["mr"].inputs; q[1].default_value, q[2].default_value, q[3].default_value, q[4].default_value = g("fog")[1], g("fog")[2], 0, g("fog")[3]
    w = MV["world"]; h, t = L(g("hor")), L(g("top")); w["hor"].color = h; w["mid"].color = tuple((x + y) / 2 for x, y in zip(h, t)); w["top"].color = t; MV["amb"].default_value = g("amb"); s = R["sun"]; s.data.color = L(g("sun")[0])[:3]; s.data.energy = g("sun")[1]; s.rotation_euler = V(g("sun")[2]).to_track_quat("-Z", "Y").to_euler()
    X["keyc"] = (L(g("key")[0]), g("key")[1]); X["rimc"] = (L(g("rim")[0]), g("rim")[1])
    if "winsky" in X and "win" in a: X["winmat"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = L(_mix(a["win"], b.get("win", a["win"]), k))
def rig(key=1, rim=1, side=-1):  # soft key up beside the camera, coloured rim behind the subject; sized by distance
    t, c = X["tg"], X["loc"]; v = (c - t); L = max(3.2, min(v.length, 13)); v.z = 0; v = v.normalized() if v.length > .01 else V((0, -1, 0)); s = V((-v.y, v.x, 0)) * side
    for o, pos, col, e, k in ((R["key"], t + v * L * .85 + s * L * .55 + V((0, 0, L * .55)), X["keyc"], key, 21), (R["rim"], t - v * L * .75 - s * L * .5 + V((0, 0, L * .7)), X["rimc"], rim, 26)): aim(o, pos, t); o.data.color = col[0][:3]; o.data.energy = col[1] * e * k * L ** 2 / 4; o.data.size = L * .42
def act(who, x, y, rot, t, pose=None, face="neutral", z=0, scale=None, live=True, seed=None, wear=(), tilt=0):
    """place a rig. pose: dict or [(t, dict)] keys (degrees); face: name or [(t, name)]; wear: optional costume pieces; tilt: -90 lies on the back, head toward where the back was"""
    r = R[who]; r.show(True); p = keyed(pose, t) if isinstance(pose, list) else (pose or {}); p = alive(p, t, (seed if seed is not None else len(who))) if live else p
    for n, objs in r.opt.items():
        for o in objs: o.hide_render = n not in wear
    if hasattr(r, "hood"): r.hood(True)
    r.pose(p, t); r.place(x, y, rot, z, scale or SCALE.get(who, 1)); k = face if isinstance(face, str) else [v for a, v in face if t >= a][-1]
    if tilt: r.root.rotation_euler = (math.radians(tilt), 0, math.radians(rot))
    if "+" not in k and (X.get("abs", t) + len(who) * .37) % 2.9 > 2.78 and k + "+blink" in r.faces: k += "+blink"  # blinks run on the film clock, not the shot's (or everyone would blink at the same moment of every shot)
    r.face(k); return r
def wk(who, x, y, rot, t, s=0, face="smile", rate=1.7, amp=24, arms=18, z=0, scale=None, wear=(), **k): return act(who, x, y, rot, t, walk(t + s, rate, amp, arms, 2, **k), face, z=z, scale=scale, live=False, wear=wear)
def rn(who, x, y, rot, t, s=0, face="shout", rate=2.8, z=0, scale=None, wear=(), **k): return act(who, x, y, rot, t, run(t + s, rate, **k), face, z=z, scale=scale, live=False, wear=wear)
def cam(t, keys, tgt=None, shake=.012, linear=False, dof=None, roll=0, fstop=None):
    """keys: [(t, loc, target, lens)]"""
    f = (lambda k: max(0, min(1, k))) if linear else ez; c = R["cam"]; loc = V(keyed([(k[0], k[1]) for k in keys], t, f)); tg = V(tgt) if tgt is not None else V(keyed([(k[0], k[2]) for k in keys], t, f)); ln = keyed([(k[0], k[3]) for k in keys], t, f)
    j = lambda s: noise.noise((t * 1.4, s, 0)) * 2; loc += V((j(1), j(2), j(3))) * shake; tg += V((j(4), j(5), j(6))) * shake; aim(c, loc, tg); c.rotation_euler.rotate_axis("Z", math.radians(roll + j(7) * shake * 14)); c.data.lens = ln; c.data.dof.focus_distance = dof or (tg - loc).length; X["tg"] = tg; X["loc"] = loc
    if fstop: c.data.dof.aperture_fstop = fstop
def push(t, T, a, b, tg, l0, l1=None, tg2=None, **k): cam(t, [(0, a, tg, l0), (T, b, tg2 or tg, l1 or l0)], **k)
def use(n): F.COL[n].hide_render = False; return X.get(n)
def at(e, loc, rot=(0, 0, 0), s=1): e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; e.scale = (s,) * 3 if not hasattr(s, "__len__") else s; return e
def hp(r, p): bpy.context.view_layer.update(); return r.head.matrix_world @ V(p)  # a point in character space on the head -> world
def bp(r, p): bpy.context.view_layer.update(); return r.body.matrix_world @ V(p)  # a point in body space (shoulders at z 1.8) -> world
def hold(n, r, side="R", off=(0, 0, 0), rot=None, s=1):  # a prop in a hand: it follows the arm
    h = r.hand(side); return at(use(n), (h.x + off[0], h.y + off[1], h.z + off[2]), rot if rot is not None else (0, 0, math.degrees(r.root.rotation_euler.z)), s)
def kitty(x, y, z=0, rot=0, cape=True, s=1.0):  # the gray cat with the bandaid; rot 0 faces the camera (-y)
    at(use("cat"), (x, y, z), (0, 0, rot), s)
    if cape: at(use("catcape"), (x, y, z), (0, 0, rot), s)
def build_common():
    global sc; sc = F.sc; F.CUR[0] = None; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes["Background"]; tc = t.nodes.new("ShaderNodeTexCoord"); sp = t.nodes.new("ShaderNodeSeparateXYZ"); rp = t.nodes.new("ShaderNodeValToRGB"); t.links.new(tc.outputs["Generated"], sp.inputs[0]); t.links.new(sp.outputs[2], rp.inputs[0]); t.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = .0; e[1].position = .62; m = e.new(.22); MV["world"] = dict(hor=e[0], mid=e[1], top=e[2]); MV["amb"] = bg.inputs[1]
    R["sun"] = light("SUN", (0, 0, 50), 2, "#ffffff"); R["sun"].data.angle = .06; R["key"] = light("AREA", (0, 0, 5), 100, "#ffffff", 3); R["rim"] = light("AREA", (0, 0, 5), 100, "#ffffff", 3)
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); sc.camera = o; c.clip_start = float(os.environ.get("CLIP", .05)); c.clip_end = 1500; c.dof.use_dof = True; c.dof.aperture_fstop = 1.4; R["cam"] = o
DEFAULT_FACES = ("neutral", "neutral+blink", "smile", "smile+blink", "happy", "worried", "scared", "grin", "sad", "shout", "awe", "sly", "determined")
def film(shots_file, END, out="out/villain"):
    """the whole pipeline for one episode: python villainN.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--chunk k/n] [--times 0.2,0.8] [--list]
    --part deals frames out in blocks of 30 (every process builds the whole film: about 6 GB each); --chunk cuts the film into n pieces in order (each process builds only what its piece needs)"""
    global A; ap = argparse.ArgumentParser(); [ap.add_argument("--" + k, default=d) for k, d in (("out", out), ("shots", ""), ("part", "0/1"), ("times", ""))]; ap.add_argument("--fps", type=int, default=60); ap.add_argument("--scale", type=float, default=1); ap.add_argument("--samples", type=int, default=24); ap.add_argument("--list", action="store_true"); ap.add_argument("--chunk", default=""); A = ap.parse_args()
    G = globals(); G["END"] = END; exec(compile(open(shots_file).read(), shots_file, "exec"), G); SHOTS.sort(key=lambda s: s["t0"])
    for i, s in enumerate(SHOTS): s["t1"] = SHOTS[i + 1]["t0"] if i + 1 < len(SHOTS) else END
    if A.list: [print(f'{s["t0"]:7.2f} {s["t1"] - s["t0"]:5.2f} {s["name"]:16s} {s["set"]} {s["mood"]}') for s in SHOTS]; print(f"{len(SHOTS)} shots, END {END}, {round(END * A.fps)} frames at {A.fps} fps; longest {max(s['t1'] - s['t0'] for s in SHOTS):.2f} s, shortest {min(s['t1'] - s['t0'] for s in SHOTS):.2f} s"); sys.exit()
    want = [s for s in SHOTS if not A.shots or s["name"] in A.shots.split(",")]; jobs = []
    for s in want:
        f0, f1 = round(s["t0"] * A.fps), round(s["t1"] * A.fps)
        for f in range(f0, f1) if not A.times else [min(f1 - 1, round((s["t0"] + float(x) * (s["t1"] - s["t0"])) * A.fps)) for x in A.times.split(",")]: jobs.append((s, f))
    k, n = map(int, A.part.split("/")); jobs = [j for i, j in enumerate(jobs) if (i // 30) % n == k] if not A.times else jobs[k::n]
    if A.chunk: k, n = map(int, A.chunk.split("/")); jobs = jobs[len(jobs) * k // n:len(jobs) * (k + 1) // n]
    os.makedirs(A.out, exist_ok=True); path = lambda f: os.path.join(os.path.abspath(A.out), f"f_{f:05d}.jpg"); jobs = [j for j in jobs if not os.path.exists(path(j[1]))]
    if not jobs: print("nothing to do"); sys.exit()
    T0 = time.time(); F.init(); build_common(); inks(); X["badges"] = []
    for n_ in sorted({j[0]["set"] for j in jobs}): SETS[n_]()
    if "winsky" in X: X["winmat"] = X["winsky"].data.materials[0]
    build_props(); X["ranks"] = [Rank(i) for i in range(6)]; R["hose"] = F.String("hose", .07, 48, "#3f8a3c", 0); R["jet"] = F.String("jet", .1, 32, "#9fdcff", .7); R["leash"] = F.String("leash", .03, 24, "#d8362e", 0); F.CUR[0] = None; PROPS = [n_ for n_ in F.COL if n_ not in SETS and n_ not in ("hose", "jet", "leash", "ranks")]
    HELP = G.get("HELP", {}); FACES = G.get("FACES", {})
    def flat(c): return [y for x in c for y in (flat(x) if isinstance(x, (tuple, frozenset)) else [x])]
    def who(c): return {x for x in flat(c.co_consts) if isinstance(x, str) and x in cast.CAST} | {w for n_ in c.co_names for w in HELP.get(n_, ())} | {w for q in c.co_consts if hasattr(q, "co_consts") for w in who(q)}
    NEED = set().union(*(who(s["f"].__code__) for s in {id(j[0]): j[0] for j in jobs}.values()))
    for w in cast.CAST:
        if w not in NEED: continue
        r = cast.make(sc, w, tuple(dict.fromkeys(("neutral",) + tuple(FACES.get(w, DEFAULT_FACES))))); dress(r); R[w] = r
        for o in r.objs:
            if o.type == "MESH":
                for sl in o.material_slots:
                    if sl.material and not sl.material.get("fg") and sl.material.name != "void": sl.material["fg"] = 1; F.fogged(sl.material)
        for m in r.faces.values():
            if not m.get("fg"): m["fg"] = 1; F.fogged(m)
    RIGS = [R[w] for w in cast.CAST if w in R]
    sc.render.engine = "BLENDER_EEVEE"; e = sc.eevee; e.taa_render_samples = A.samples; e.use_raytracing = False; e.use_shadows = True; e.shadow_ray_count = 1; e.shadow_step_count = 4; e.shadow_resolution_scale = .6 if A.scale < .5 else 1; e.use_fast_gi = True; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x = int(1080 * A.scale); sc.render.resolution_y = int(1920 * A.scale); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96; print(f"BUILT {time.time() - T0:.0f}s", flush=True)
    EACH = G.get("EACH")
    for s, f in jobs:
        t = max(0, f / A.fps - s["t0"]); X["key"] = X["rimk"] = 1; X["side"] = -1; X["abs"] = f / A.fps; X["badges"] = []; X["mood2"] = None
        for n_, c in F.COL.items(): c.hide_render = n_ in PROPS or (n_ in SETS and n_ != s["set"])
        for q in RIGS:
            q.show(False)
            if hasattr(q, "_pale"): pale(q, False)
        for n_ in ("hose", "jet", "leash"): R[n_].o.hide_render = True
        screen(); R["cam"].data.dof.aperture_fstop = 1.4
        if "scan" in X: X["scan"].location.z = -9
        if "jaildoor" in X: X["jaildoor"].rotation_euler = (0, 0, 0)
        if "water" in X: X["water"].location.z = -6
        if "blanket" in X: X["blanket"].hide_render = False
        if "eye" in X: X["eye"].location = (0, 8.2, 5.75)
        for o in X.get("rday", ()): o.location.z = 20.6
        if "poster" in X: X["poster"].location.z = 8.6
        if "dogtail" in X: X["dogtail"].rotation_euler = (0, 0, 0)
        if EACH: EACH(X["abs"])
        s["f"](t, s["t1"] - s["t0"]); m2 = X["mood2"] or (s["mood"], 0); mood(s["mood"], *m2); rig(X["key"], X["rimk"], X["side"]); _badges()
        sc.render.filepath = path(f); a = time.time(); bpy.ops.render.render(write_still=True); print(f"{s['name']} {f} {time.time() - a:.2f}", flush=True)
