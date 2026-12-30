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
import film as F, cast, powers, soft_hair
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
 "crook3": dict(skin="#f0c8a8", hair=("#5a2a16", "#9a4a26", "#c8743a"), style="choppy", cloth="#eeeeea", cloth2="#d8d8d4", glow="#eeeeea", glow2="#eeeeea", legs="#e6e6e2"),  # (no stubble: under green hair it read as a green beard)
 "principal": dict(skin="#e9c0a0", hair=("#5a554e", "#8a857c", "#b8b2a6"), style="short", cloth="#7a5a44", cloth2="#684a38", glow="#7a5a44", glow2="#684a38", legs="#4a3a30", suit=1),
 "teacher": dict(skin="#d9a47c", hair=("#2a1410", "#5a2e20", "#8a4a34"), style="long", cloth="#3fa392", cloth2="#348a7c", glow="#f7efe0", glow2="#ffffff", legs="#4a4f6a"),
 "numberone": dict(skin="#f1c9a8", hair=("#111118", "#262633", "#454559"), style="short", cloth="#16151d", cloth2="#1f1d28", glow="#2b2836", glow2="#3a3646", legs="#121118", coat=1, gloves=1),
 "brick": dict(skin="#c98d62", hair=("#14121c", "#2c2838", "#4a4658"), style="choppy", cloth="#3a3d4c", cloth2="#30333f", glow="#d8483a", glow2="#ff8a70", legs="#23242c"),
 "pedA": dict(skin="#e8b890", hair=("#3a2416", "#70482c", "#a06c44"), style="short", cloth="#ff7a2a", cloth2="#e8641a", glow="#fff2d8", glow2="#ffffff", legs="#2f5fb8"),
 "pedB": dict(skin="#b87a50", hair=("#140c08", "#33201a", "#5a3a2a"), style="curly", cloth="#22b8a8", cloth2="#18a092", glow="#fff6e0", glow2="#ffffff", legs="#6a4a8a"),
 "pedC": dict(skin="#f0c8a8", hair=("#7a5528", "#c4934a", "#ecc67c"), style="long", cloth="#e84a5a", cloth2="#d03a4a", glow="#ffe9a8", glow2="#ffffff", legs="#3a8a5a"),
 "pedD": dict(skin="#d9a47c", hair=("#14121c", "#2a2836", "#4c4a60"), style="choppy", cloth="#8a5ae0", cloth2="#7648c8", glow="#f4f0ff", glow2="#ffffff", legs="#e8b84a"),
 "captain": dict(skin="#e8b890", hair=("#8a6020", "#d0a040", "#f4d880"), style="short", cloth="#f4f6fa", cloth2="#dfe3ea", glow="#f2b830", glow2="#fff0b0", legs="#2f6fd0"),
})
cast.CAST["kid2"] = dict(cast.CAST["kid2"], skin="#ecbf98")  # (this film only, in memory: the fire kid's skin a shade warmer; cast.py itself is untouched)
_T = soft_hair.TINT  # hair for the series (soft_hair.py styles and colours; a 4th colour = streaks). This film only, in memory; Milo, his parents, granny, Dustin, cop1, big3, crook1 and the principal keep theirs
HAIR = dict(skye=("pony", _T["black"] + ("#4fb0ff",)), kid2=("spiky", _T["red"]), curly=("afro", _T["silver"]), june=("puffs", _T["black"] + ("#ffd23a",)), finn=("swoop", _T["green"]), junie=("waves", _T["blue"]), ben=("swoop", _T["copper"]), sam=("spiky", _T["blonde"]),
            tiny=("hawk", _T["copper"]), brick=("hawk", _T["black"] + ("#ff4a3a",)), big1=("swoop", _T["purple"]), big2=("afro", _T["black"]), teacher=("bob", _T["teal"]), numberone=("swoop", _T["silver"]), captain=("swoop", _T["blonde"]), cop2=("short", None),
            crook2=("afro", _T["black"]), crook3=("hawk", _T["green"]), pedA=("spiky", _T["blonde"]), pedB=("afro", _T["copper"]), pedC=("braids", _T["brown"] + ("#ffc04a",)), pedD=("buns", _T["purple"]))
for _k, (_s, _c) in HAIR.items(): cast.CAST[_k] = dict(cast.CAST[_k], style=_s, **({"hair": _c} if _c else {}))
SCALE = dict(vmilo=.86, skye=.86, dustin=.86, tiny=.6, big1=1.0, big2=1.03, big3=.98, granny=.9, principal=1.06, teacher=1.0, numberone=1.18, brick=1.3, captain=1.2, kid2=.85, curly=.85, junie=.86, finn=.86, ben=.88, june=.86, sam=.86, pedA=1.0, pedB=1.02, pedC=.85, pedD=.86)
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
    o = F.prim("uv", seg, seg // 2 + 2); o.location = loc; o.scale = s if hasattr(s, "__len__") else (s,) * 3; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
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
    if "hero" in k: powers.dress(r, k["hero"], repaint, cast, cape_mesh); powers.attach(r, k["hero"])  # a hero suit in the power's colours, and the power itself (powers.py); act() keeps it moving
    if "power" in k: powers.attach(r, k["power"])  # the power without the suit (Milo's purple smoke)
    if "cape" in k: [cast.hang(o, r.body, B) for o in cape_mesh(*k["cape"])]
    if "optcape" in k: cm = cape_mesh(*k["optcape"], name="blackcape", collar="#c8201c"); r.capep = cast.empty("capep", (0, .5, 2.0), r.body); r.opt["cape"] = [cast.hang(cm[0], r.capep, (0, .5, 4.0))] + [cast.hang(o, r.body, B) for o in cm[1:]]  # the cloth swings on a pivot at the shoulders (act() drives it)
    if k.get("glasses"):
        g = cast.mat("glasses", "#1c1a22", rough=.3)
        for m in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.15, minor_radius=.024, major_segments=24, minor_segments=8, location=(m * .185, -.63, 4.72), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(g); cast.hang(o, r.neck, NK)
        cast.hang(cast.limbbox((0, -.63, 4.74), (.1, .03, .03), g, bevel=0), r.neck, NK)
    if k.get("bun"): cast.hang(_sphere((0, .38, 5.5), (.3, .3, .26), cast.mat("bun", cast.CAST[r.who]["hair"][1], rough=.8, glow=.1)), r.hairp, (0, 0, 4.97))
    if k.get("gluemouth"): r.opt["glue"] = [cast.hang(_sphere(p, q, cast.mat("glue", "#fbfbf4", rough=.3, glow=.25), 12), r.neck, NK) for p, q in (((.2, -.615, 4.4), (.1, .03, .08)), ((.3, -.61, 4.27), (.06, .03, .1)), ((-.04, -.615, 4.33), (.13, .03, .06)), ((-.22, -.61, 4.38), (.07, .03, .06)))]
    if k.get("eyes"):  # two small red lights inside the hood (the face is never seen)
        for m in (-1, 1): o = _sphere((m * .2, -.62, 4.72), (.07, .03, .045), cast.mat("eye", "#ff3a2a", emit="#ff3a2a", es=3)); o.name = "hoodeye"; cast.hang(o, r.neck, NK)
    for o in r.objs:  # hair throws no shadow: strand shadows made dark blotches on the faces
        if "hair" in o.name.lower() or o.type == "CURVES": o.visible_shadow = False
    r.objs += [o for o in bpy.data.objects if o not in before]
KIT = dict(crook1=dict(paint=_stripes), crook2=dict(paint=_stripes), crook3=dict(paint=_stripes), cop1=dict(paint=_star, cape=("#d8362e", 1.0, 2.5, .9), power="electric"), cop2=dict(paint=_star, cape=("#d8362e", 1.0, 2.5, .9), power="fire"),
           granny=dict(glasses=1, bun=1), dustin=dict(gluemouth=1, hero="glue"), skye=dict(hero="water"), kid2=dict(hero="fire"), curly=dict(hero="ice"), june=dict(hero="electric"), finn=dict(hero="leaf"), principal=dict(glasses=1), teacher=dict(glasses=1), numberone=dict(eyes=1), vmilo=dict(optcape=("#15131b", .12, 2.9, 1.0), power="smoke"), captain=dict(paint=_star, cape=("#2f6fd0", .15, 2.9, 1.0), power="water"), junie=dict(hero="water"), ben=dict(hero="fire"), sam=dict(hero="electric"))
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
    def put(s, pos, camloc, txt, label, col, k, roll=0.0):
        s.e.location = pos; s.e.rotation_euler = (V(camloc) - V(pos)).to_track_quat("-Y", "Z").to_euler(); s.e.rotation_euler.rotate_axis("Y", roll); s.e.scale = (k,) * 3; s.num.data.body = txt; s.num.data.size = min(1.0, 5.0 / max(1, len(txt))); s.lab.data.body = label; s.lab.data.size = min(.3, 4.6 / max(1, len(label)))
        s.num.data.materials[0] = X["ink"][col]; s.rim.data.materials[0] = s.tip.data.materials[0] = X["glow"][col]; s.lab.data.materials[0] = X["ink"]["gold" if label not in ("VILLAIN", "HERO") else "white"]
TICK = .42  # a changed number counts to its new value like a ticker for this long (it starts on the narrator's word)
def badge(r, txt, label="VILLAIN", col="red", age=9.0, slot=0, k=None, dz=0.0, off=(0, 0, 0), prev=None):
    """show a rank over rig r (resolved after the shot has set its camera); age = seconds since the number changed: it pops, shakes, bounces and, given prev ("#1000"), counts from it like a ticker; k = size (default: grows with distance so it stays readable)"""
    X["badges"].append((slot, r, txt, label, col, age, k, dz, off, prev))
def _count(prev, txt, age):
    if prev is None or not 0 <= age < TICK: return txt
    a, b = int(prev.strip("#") or 0), int(txt.strip("#")); return "#%d" % max(1, round(a + (b - a) * (1 - (1 - age / TICK) ** 2)))
def _badges():
    F.COL["ranks"].hide_render = False; bpy.context.view_layer.update(); c = X["loc"]
    for b in X["ranks"]: b.e.location = (0, 0, -80)
    for slot, r, txt, label, col, age, k, dz, off, prev in X["badges"]:
        s = r.root.scale.z if r is not None else 1; p = (r.neck.matrix_world.translation if r is not None else V((0, 0, 0))) + V(off); d = (c - p).length; k = k or max(.56, min(1.15, d / 16)); pop = 1 + .22 * max(0, 1 - age / .3) ** 2  # the pop grows from the middle of the plate (in a close-up it must not leave the frame, even with the caption's punch-in)
        sh = max(0.0, 1 - age / .55) ** 2 if age >= 0 else 0.0; q = p + V((0, 0, 1.75 * s + 1.42 * k + dz + .12 * k * abs(math.sin(age * 10.5)) * sh)) if r is not None else p  # shake and bounce die out in half a second
        X["ranks"][slot].put(q, c, _count(prev, txt, age), label, col, k * pop, math.radians(7 * math.sin(age * 38) * sh))
        if prev is not None and 0 <= age < .55: burst(q + V((0, 0, .5 * k)), age, 6, 2.5 * k, 1.1 * k)
def screen(txt="", col="grey", size=None, pop=None):  # the machine's screen (pop = seconds since the word slammed on: it lands big and rings)
    if "scr" not in X: return
    o = X["scr"]; k_ = 1 + (.34 * math.exp(-pop * 7) * math.cos(pop * 24) if pop is not None and pop >= 0 else 0); o.scale = (k_, k_, 1); X["scr_rim"].scale = (1 + (k_ - 1) * .12, 1, 1 + (k_ - 1) * .3); o.data.body = txt; n = txt.count("\n") + 1; o.data.size = size or min(1.8 if n == 1 else 1.3, 11.6 / max(1, max(len(q) for q in txt.split("\n")))); o.data.materials[0] = X["ink"][col]; X["scr_rim"].data.materials[0] = X["glow"][col]
    for b, c in X.get("beacons", ()): b.data.materials[0] = X["glow"][c if c == col else "off"]; b.scale = (.42 * (1.18 if c == col and int(X.get("abs", 0) / .4) % 2 else 1.0),) * 3
def inks():
    X["ink"] = dict(red=M("#ff2020", emit=1.35, fogon=False), blue=M("#2a78ff", emit=1.4, fogon=False), white=M("#ffffff", emit=1.0, fogon=False), gold=M("#ffcf3a", emit=1.2, fogon=False), grey=M("#6a7184", emit=.7, fogon=False))
    X["glow"] = dict(red=M("#ff2a2a", emit=1.6, fogon=False), blue=M("#3a8aff", emit=1.6, fogon=False), grey=M("#8a93a8", emit=.5, fogon=False), gold=M("#ffcf3a", emit=1.3, fogon=False), white=M("#ffffff", emit=1.0, fogon=False), off=M("#3a3f4e", rough=.4, var=.03))
# ================================================================= small builders
def checker(c1, c2, scale=.25, rough=.6):
    m = bpy.data.materials.new("chk"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; N = t.nodes.new; tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); cb = N("ShaderNodeCombineXYZ"); ck = N("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = scale; ck.inputs["Color1"].default_value = cast.lin(c1); ck.inputs["Color2"].default_value = cast.lin(c2); cb.inputs[2].default_value = .5; t.links.new(tc.outputs["Object"], sp.inputs[0]); t.links.new(sp.outputs[0], cb.inputs[0]); t.links.new(sp.outputs[1], cb.inputs[1]); t.links.new(cb.outputs[0], ck.inputs["Vector"]); t.links.new(ck.outputs["Color"], b.inputs["Base Color"]); return F.fogged(m)
def quad(x0, y0, x1, y1, m, z=0.0): return mesh([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m)
GRASS = lambda: M("#6fd24a", var=.1, scale=.45, rough=.95); ASPH = lambda: M("#5a6072", var=.1, scale=.8); WALK = lambda: M("#cfd2d8", var=.07); TRIM = lambda: M("#f4efe4", var=.04)
def outdoors(ox, oy=0, seed=0, hills=True):
    r = random.Random(seed); quad(ox - 170, oy - 150, ox + 170, oy + 190, GRASS(), -.04); cm = M("#ffffff", var=.03, rough=1, fogon=False)
    cl = []
    for i in range(9): x, y, z, s = ox + r.uniform(-150, 150), oy + r.uniform(70, 170), r.uniform(42, 70), r.uniform(7, 12); cl += [blob((x + k * s * .8, y, z + (k % 2) * s * .2), (s, s * .7, s * .5), cm, i * 5 + k, None, .2, 2) for k in range(3)]
    for i in range(4): x, y, z, s = ox - 110 + i * 70 + r.uniform(-12, 12), oy + (r.uniform(-150, -60) if i % 2 else r.uniform(60, 110)), r.uniform(30, 40), r.uniform(4, 6); cl += [blob((x + k * s * .8, y, z + (k % 2) * s * .2), (s, s * .7, s * .5), cm, 60 + i * 5 + k, None, .2, 2) for k in range(3)]  # a few lower, nearer clouds (some behind the town cameras' backs, some in view)
    cl = [(o, o.location.x) for o in cl]; wm(lambda t: [setattr(o.location, "x", x0 + 1.6 * t) for o, x0 in cl])  # the clouds drift
    if hills: [blob((ox + x, oy + y, -q * .55), (q, q * .9, q * .5), M("#84d85c", var=.12, scale=.2), i, None, .25, 2) for i, (x, y, q) in enumerate([(-70, 110, 44), (10, 130, 58), (85, 112, 46), (150, 96, 40), (-140, 92, 44)])]
def flower(x, y, c, z=0.0, s=1.0, parent=None):
    E = F.empty("flower", (x, y, z)); link(E); E.parent = parent; box((0, 0, .45 * s), (.07, .07, .9 * s), M("#3f8a3c"), bevel=0, parent=E); blob((0, 0, .95 * s), (.26 * s, .26 * s, .2 * s), M(c, var=.1), int(x * 7 + y * 3) % 50, E, .18, 1); blob((0, -.02, 1.0 * s), .1 * s, M("#ffd84a"), 1, E, .05, 1)
    wm(lambda t: setattr(E, "rotation_euler", (math.radians(5 * math.sin(t * 1.7 + x * 1.3)), math.radians(6 * math.sin(t * 1.3 + x * 2.1 + y)), 0)))  # flowers nod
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
    for i, c in enumerate(cols):
        px, py, pz = r.uniform(-.7, .7), r.uniform(-.4, .4), z + i * .8 + r.uniform(0, .5) - .3; E = F.empty("balloon", (x, y, .3)); link(E); _b = _sphere((px, py, pz), (.62, .62, .76), M(c, rough=.3, var=.03), 16); link(_b); _b.parent = E; cyl((px, py, pz - .76), (0, 0, 0), .012, .012, M("#f4f4f4"), 5, E)
        wm((lambda E, i: lambda t: setattr(E, "rotation_euler", (math.radians(2.4 * math.sin(t * 1.3 + i * 1.9 + x)), math.radians(3.0 * math.sin(t * 1.05 + i * 2.7 + x)), 0)))(E, i))  # balloons sway on their strings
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
    F.CUR[0] = "hall"; W = M("#4f9cff", var=.04, scale=.3); T = TRIM(); NV = M("#27304c", rough=.5, var=.06); ST = M("#5f6ff0", rough=.45, metal=.25, var=.06); DK = M("#2a3350", rough=.4, var=.05)
    quad(-40, -70, 40, 16, checker("#ffcf4a", "#f1e2b4", .3), -.02); box((0, -16, .02), (4.6, 38, .05), M("#c8392b", var=.08), bevel=0); box((0, 14.3, 16), (90, .6, 32), W, bevel=0); box((0, 13.9, 2.2), (90, .3, 4.4), M("#7a4fe0", var=.05), bevel=0); box((0, 13.85, 4.5), (90, .4, .3), T)
    for s in (-1, 1):
        box((s * 36, -20, 16), (.6, 80, 32), W, bevel=0); box((s * 35.6, -20, 2.2), (.3, 80, 4.4), M("#7a4fe0", var=.05), bevel=0)
        box((s * 14.7, 13.6, 14), (5.2, .2, 13), M("#eef8ff", emit=1.25, fogon=False), bevel=0); box((s * 14.7, 13.5, 14), (.22, .3, 13), T); [box((s * 14.7, 13.5, z), (5.6, .3, .22), T) for z in (7.5, 11, 14, 17, 20.5)]; [box((s * 14.7 + q * 2.7, 13.5, 14), (.22, .3, 13.2), T) for q in (-1, 1)]
        box((s * 8.9, 13.55, 14.5), (3.0, .15, 13), M("#c8392b" if s < 0 else "#2f6fd0", var=.1), bevel=0); text("V" if s < 0 else "H", (s * 8.9, 13.42, 17), 2.2, M("#1a1420" if s < 0 else "#f6d060", var=.02), (90, 0, 0)); mesh([(s * 8.9 - 1.5, 13.55, 8), (s * 8.9 + 1.5, 13.55, 8), (s * 8.9, 13.55, 6.6)], [(0, 1, 2)], M("#c8392b" if s < 0 else "#2f6fd0", var=.1))
        for y in range(-26, 2, 7): cyl((s * 3.4, y, 0), (s * 3.4, y, 2.3), .12, .1, M("#d8b04a", rough=.3, metal=.7), 10); blob((s * 3.4, y, 2.42), .2, M("#e8c05a", rough=.3, metal=.7), 1, None, .02, 2); cyl((s * 3.4, y, 0), (s * 3.4, y, .12), .42, .42, M("#d8b04a", rough=.3, metal=.7), 14)
        for y in range(-26, -5, 7): cyl((s * 3.4, y, 2.05), (s * 3.4, y + 7, 2.05), .07, .07, M("#b02a2a", var=.1), 8)
    for x in (-18.2, -11.2, -6.6, 6.6, 11.2, 18.2): cyl((x, 13.2, 0), (x, 13.2, 25), .8, .7, T, 16); box((x, 13.2, .5), (2.2, 2.2, 1), T); box((x, 13.2, 25.3), (2.4, 2.4, .8), T)
    X["rday"] = [box((0, 13.6, 20.6), (13, .3, 2.8), M("#27304c", var=.05)), text("RANKING DAY", (0, 13.4, 20.6), 1.5, M("#f6d060", emit=.7, fogon=False), (90, 0, 0))]  # a shot can lift the banner out of sight (X["rday"][i].location.z = 60; put back every frame)
    for k in range(36): x = -26.5 + k * 1.5; z = 24.2 - 1.0 * math.sin(math.pi * ((k % 12) + .5) / 12); flag(mesh([(-.5, 0, 0), (.5, 0, 0), (0, 0, -1.3)], [(0, 1, 2)], M(("#e05a3a", "#f2c14e", "#4aa3df", "#8fd36a")[k % 4]), loc=(x, 13.5, z)), 11, 3.1, k * .7)
    board(-25.5, 13.7, "TOP VILLAINS", ["#1  ? ? ?", "#2  THE CUTTER", "#3  DR. NOBODY", "#12  BRICK", ". . ."], "red"); X["milorow"] = text("#1000  MILO", (-25.5, 13.5, 5.6), .66, X["ink"]["red"], (90, 0, 0)); box((-25.5, 13.58, 5.6), (8.2, .1, 1.2), M("#2b3352"), bevel=.1)
    board(25.5, 13.7, "TOP HEROES", ["#1  CAPTAIN BRIGHT", "#2  SUNNY SUE", "#3  GOOD GUS", ". . ."], "blue")
    balloons(-20.5, 11.5, ("#e05a3a", "#f2c14e", "#d8483a"), 1); balloons(20.5, 11.5, ("#4aa3df", "#f2c14e", "#3f7fe0"), 2); balloons(-31, 6, ("#e05a3a", "#8fd36a"), 3, 6); balloons(31, 6, ("#4aa3df", "#f2c14e"), 4, 6)
    # the machine: plinth, body with a control panel and one eye, the big screen on top, antennae
    cyl((0, PLAT[1], 0), (0, PLAT[1], .3), 2.4, 2.4, NV, 32); cyl((0, PLAT[1], .3), (0, PLAT[1], .345), 2.15, 2.15, M("#6fe0ff", emit=1.1, fogon=False), 32); cyl((0, PLAT[1], .345), (0, PLAT[1], .36), 1.9, 1.9, NV, 32)
    box((0, 10.4, .4), (9.6, 5.6, .8), DK, bevel=.2); box((0, 10.4, 3.7), (6.6, 3.6, 6.0), ST, bevel=.4); box((0, 8.56, 2.9), (4.4, .12, 2.6), DK, bevel=.1)
    pl = [box((-1.5 + i * .6, 8.46, 3.5), (.34, .1, .34), M(c, emit=1.2, fogon=False), bevel=.06) for i, c in enumerate(("#ff5a4a", "#f2c14e", "#6fe0ff", "#8fd36a", "#f2c14e", "#ff5a4a"))]
    wm(lambda t: [setattr(o, "scale", (1.35, 1, 1.35) if (int(t / .4) + i) % 3 == 0 else (1, 1, 1)) for i, o in enumerate(pl)]); wm(lambda t: setattr(X["eye"].location, "x", .14 * math.sin(t * 1.3)))  # the panel lights chase (each state 0.4 s), the eye wanders
    box((0, 8.46, 2.4), (2.6, .1, .26), M("#0c0e16")); [box((sx * 2.75, 8.6, 3.7), (.5, .3, 4.6), DK, bevel=.1) for sx in (-1, 1)]; [cyl((sx * 3.3, 10.4, 5.2), (sx * 4.6, 10.4, 6.4), .3, .26, DK, 12) for sx in (-1, 1)]
    er = cyl((0, 8.75, 5.75), (0, 8.4, 5.75), .86, .86, DK, 28); e = _sphere((0, 8.42, 5.75), (.62, .3, .62), M("#6fe0ff", emit=1.5, fogon=False)); link(e); X["eyeparts"] = [(er, er.location.z), (e, e.location.z)]; p = _sphere((0, 8.2, 5.75), (.24, .12, .24), M("#0c0e16", rough=.2)); link(p); X["eye"] = p
    box((0, 10.4, 7.4), (3.2, 2.4, 1.6), DK, bevel=.15); box((0, 10.0, 10.7), (11.2, 2.6, 5.2), DK, bevel=.3); X["scr_rim"] = box((0, 8.72, 10.7), (10.5, .1, 4.5), X["glow"]["grey"], bevel=.12); box((0, 8.66, 10.7), (10.0, .1, 4.0), M("#fff6ee", emit=1.05, fogon=False), bevel=.08)
    X["scr"] = text("", (0, 8.58, 10.66), 1.8, X["ink"]["grey"], (90, 0, 0), ext=.05); X["beacons"] = []
    for sx, c in ((-1, "red"), (1, "blue")): cyl((sx * 4.2, 10.2, 13.3), (sx * 4.8, 10.2, 15.2), .1, .08, DK, 8); b = _sphere((sx * 4.8, 10.2, 15.4), .42, X["glow"]["off"]); link(b); X["beacons"].append((b, c))
    bpy.ops.mesh.primitive_torus_add(major_radius=2.0, minor_radius=.07, major_segments=40, minor_segments=8, location=(0, PLAT[1], -9)); o = bpy.context.object; link(o); o.data.materials.append(M("#6fe0ff", emit=2.2, fogon=False)); X["scan"] = o
    # (motion upgrade) more to look at, all low or far from the faces: plants by the outer pillars, gold arrows on the carpet, benches along the side walls
    [potplant(sx * x_, 11.2, 1.25) for sx in (-1, 1) for x_ in (11.2, 18.2)]; [mesh([(-.9, y, .06), (0, y + 1.0, .06), (.9, y, .06), (.9, y - .5, .06), (0, y + .5, .06), (-.9, y - .5, .06)], [(0, 1, 4, 5), (1, 2, 3, 4)], M("#f2c14e", rough=.5, var=.04)) for y in (-31, -24, -17, -10)]; [bench(sx * 33.6, y, -90 * sx) for sx in (-1, 1) for y in (-8, 2)]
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
    # (motion upgrade) small things on the lawn (clear of where Milo stands and of the mailbox), a car in the neighbour's drive, a pinwheel that spins; birds and leaves in the wide shots
    car(OX - 13.2, 2.2, 0, "#f2c14e"); st_ = M("#c9ced8", var=.06)
    cyl((OX - 6.7, -3.8, 0), (OX - 6.7, -3.8, .7), .28, .2, M("#3f7fd0", var=.06), 10); blob((OX - 6.7, -3.8, .88), .2, M("#f0c8a8"), 1, None, .03, 1); cyl((OX - 6.7, -3.8, .98), (OX - 6.7, -3.8, 1.6), .22, .02, M("#d8362e"), 10)  # a garden gnome
    cyl((OX - 4.6, -1.6, 0), (OX - 4.6, -1.6, .7), .34, .4, M("#3f9a8a", rough=.4), 12); cyl((OX - 4.6, -1.9, .45), (OX - 4.6, -2.5, .8), .07, .05, M("#3f9a8a", rough=.4), 8)  # a watering can
    b_ = _sphere((OX + 8.8, -1.4, .45), .45, M("#ff5a4a", rough=.4, var=.04), 14); link(b_); box((OX, 2.5, .07), (2.2, 1.0, .06), M("#c8553a", var=.1), bevel=.02); box((OX + 1.3, .3, .09), (.7, .9, .07), M("#f4f4f0", var=.04), rot=.4, bevel=.02)
    cyl((OX - 9.2, -4.6, 0), (OX - 9.2, -4.6, 1.6), .2, .15, st_, 10); cyl((OX - 9.2, -4.6, 1.6), (OX - 9.2, -4.6, 1.85), .6, .8, st_, 14); cyl((OX - 9.2, -4.6, 1.85), (OX - 9.2, -4.6, 1.88), .68, .68, M("#6fd0ff", emit=.5, rough=.15, fogon=False), 14)  # a bird bath
    box((OX - 5.5, -3.25, .8), (.06, .06, 1.6), M("#f4f4f0"), bevel=0); pw = F.empty("pinwheel", (OX - 5.5, -3.35, 1.6)); link(pw); [mesh([(0, 0, 0), (.5 * math.cos(q), 0, .5 * math.sin(q)), (.36 * math.cos(q + .9), 0, .36 * math.sin(q + .9))], [(0, 1, 2)], M(("#ff5a4a", "#f2c14e", "#4aa3df", "#8fd36a")[k], emit=.2), parent=pw) for k, q in enumerate((0, 1.571, 3.142, 4.712))]; wm(lambda t: setattr(pw.rotation_euler, "y", t * 5.0))
    wm(sky_life(OX, 0, "y"), far=True)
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
    for k in range(18): x = -8.5 + k; z = 9.4 - 1.2 * math.sin(math.pi * (k + .5) / 18); [flag(mesh([(-.3, 0, 0), (.3, 0, 0), (0, .02, -.9)], [(0, 1, 2)], M(("#e05a3a", "#f2c14e", "#4aa3df", "#8fd36a")[k % 4]), loc=(TX + x, yy, z)), 22, 3.4, k * .8) for yy in (38, -40)]
    [cyl((TX + sx * 9, yy, 0), (TX + sx * 9, yy, 9.6), .14, .1, M("#2a2d38"), 8) for sx in (-1, 1) for yy in (38, -40)]
    # (motion upgrade + "busy game map") parked cars at the kerbs (clear of every staged spot), one car that a shot may drive (X["mover"]), an ice-cream cart, a fountain in the park, balloons at the toy shop, a short sign in the store window
    [car(TX + x, y, r_, c) for x, y, r_, c in ((-3.7, -36, 0, "#e8483a"), (-3.7, 44, 0, "#f2c14e"), (-3.7, 78, 0, "#5ab860"), (3.7, -8, 180, "#22b8a8"), (3.7, 40, 180, "#3f7fd0"), (3.7, 74, 180, "#ff8a3a"))]; X["mover"] = car(TX + 2.4, -300, 180, "#ff5a4a")
    E = F.empty("icecart", (TX - 8.3, 36.6, 0)); link(E); X["icecart"] = E; E.rotation_euler = (0, 0, math.radians(90)); box((0, 0, 1.35), (2.6, 1.4, 1.5), M("#fff6ee", var=.03), parent=E, bevel=.1); box((0, -.72, 1.0), (2.62, .05, .5), M("#22b8a8", var=.04), parent=E, bevel=0); text("ICE CREAM", (0, -.74, 1.62), .3, M("#e8483a", var=.02), (90, 0, 0), ext=.02).parent = E
    [cyl((sx * 1.3, 0, .42), (sx * 1.46, 0, .42), .42, .42, M("#22242c"), 12, E) for sx in (-1, 1)]; cyl((0, .2, 2.1), (0, .2, 4.3), .06, .06, M("#e4e6ea"), 8, E); cyl((0, .2, 3.9), (0, .2, 4.6), 1.9, .05, M("#ff8a3a", var=.05), 12, E); cyl((0, .2, 3.86), (0, .2, 3.9), 1.92, 1.92, M("#fff6ee"), 12, E); [blob((-.7 + k * .7, 0, 2.3), .26, M(("#ffd0e0", "#fff0c8", "#c8a070")[k], var=.08), k, E, .1, 1) for k in range(3)]
    Fo = F.empty("fountain", (TX - 13.6, 14.4, 0)); link(Fo); X["fountain"] = Fo; st_ = M("#d9d2c4", var=.06); wt = M("#6fd0ff", emit=.7, rough=.15, fogon=False); cyl((0, 0, 0), (0, 0, .7), 1.8, 1.7, st_, 20, Fo); cyl((0, 0, .7), (0, 0, .74), 1.5, 1.5, wt, 20, Fo); cyl((0, 0, .7), (0, 0, 2.1), .32, .26, st_, 12, Fo); cyl((0, 0, 2.1), (0, 0, 2.3), .8, .9, st_, 16, Fo); cyl((0, 0, 2.3), (0, 0, 2.34), .72, .72, wt, 16, Fo)
    jets = [blob((0, 0, 2.6), (.2, .2, .5), wt, k, Fo, .1, 1) for k in range(3)]; wm(lambda t: [(setattr(o.location, "z", 2.5 + 1.0 * ((t * 1.1 + k / 3) % 1.0)), setattr(o, "scale", (1.1 - .8 * ((t * 1.1 + k / 3) % 1.0),) * 3)) for k, o in enumerate(jets)])  # the water jumps
    balloons(TX + 8.9, 22.6, ("#ff5a4a", "#f2c14e", "#4aa3df", "#8fd36a"), 7, 5.0); sign("OPEN", (TX - 9.34, -25.3, 3.5), .3, 90, (1.5, .62), "#5ab860", "#ffffff"); wm(sky_life(TX, 20, "x"), far=True)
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
    cyl((SX + 9, 3, 0), (SX + 9, 3, 13), .12, .09, M("#d0d4dc", metal=.5, rough=.3), 8); fl = mesh([(0, 0, .8), (3.4, 0, 0), (0, 0, -.8)], [(0, 1, 2)], M("#f2a03a", var=.08), loc=(SX + 9, 3, 12.0)); wm(lambda t: setattr(fl.rotation_euler, "z", math.radians(14 * math.sin(t * 3.3))))  # the flag flutters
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
    # (motion upgrade) the flood lives: the duck paddles, two paper boats and a swim ring drift, rings spread on the water; birds and leaves in the wide shots
    Bo = []; Ri = []
    for i, (x, y) in enumerate([(-6.5, -9.5), (6, -12)]): b = F.empty("boat", (x, y, .05)); link(b); b.parent = Wt; mesh([(-.7, 0, 0), (0, -.3, 0), (.7, 0, 0), (0, .3, 0), (-.95, 0, .42), (.95, 0, .42), (0, 0, .9)], [(0, 1, 4), (1, 2, 5), (2, 3, 5), (3, 0, 4), (0, 1, 2, 3), (4, 1, 5), (4, 5, 3), (1, 3, 6)], M("#ffffff", var=.02, emit=.2), parent=b); Bo.append(b)
    bpy.ops.mesh.primitive_torus_add(major_radius=.7, minor_radius=.22, major_segments=20, minor_segments=8, location=(9.5, -6, .12)); rg = bpy.context.object; link(rg); rg.parent = Wt; rg.data.materials.append(M("#ff5a4a", rough=.4, var=.04))
    for i, (x, y) in enumerate([(-10, -2), (5, -6), (30, 5)]): bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=.05, major_segments=28, minor_segments=6, location=(x, y, .03)); o = bpy.context.object; link(o); o.parent = Wt; o.data.materials.append(M("#e6f6ff", emit=1.0, fogon=False)); o.visible_shadow = False; Ri.append(o)
    def flood(t):
        d.location = (-4.5 + 1.2 * math.sin(t * .5), -5.5 + .6 * math.sin(t * .37), .1 + .05 * math.sin(t * 3)); d.rotation_euler = (0, 0, .6 * math.sin(t * .8)); rg.rotation_euler = (.08 * math.sin(t * 2), .08 * math.cos(t * 1.7), t * .3)
        for i, b in enumerate(Bo): b.location.z = .05 + .05 * math.sin(t * 2.4 + i * 2); b.rotation_euler = (.1 * math.sin(t * 1.9 + i), .12 * math.sin(t * 1.6 + i * 2), .4 * i + .25 * math.sin(t * .6 + i))
        for i, o in enumerate(Ri): ph = (t * .7 + i * .37) % 1.0; o.scale = (.5 + 2.4 * ph, .5 + 2.4 * ph, max(.05, 1 - ph))
    wm(flood); wm(sky_life(SX, 0, "y"), far=True)
def build_bed():
    F.CUR[0] = "bed"; W = M("#bfe3ea", var=.04, scale=.3); T = TRIM(); WD = M("#b9824e", kind="siding", var=.1); quad(BX - 14, -20, BX + 14, 9, M("#d9a86c", var=.1, scale=.6, kind="siding"), -.02)
    box((BX, 8.3, 9), (30, .6, 18), W, bevel=0); box((BX, 7.95, .5), (30, .2, 1.0), T); [box((BX + s * 11.3, -6, 9), (.6, 30, 18), W, bevel=0) for s in (-1, 1)]
    bpy.ops.mesh.primitive_cylinder_add(radius=4.2, depth=.06, vertices=40, location=(BX + 1.5, -3.6, .03)); o = bpy.context.object; link(o); o.data.materials.append(M("#3f7fd0", var=.12, rough=.95)); bpy.ops.mesh.primitive_cylinder_add(radius=3.2, depth=.07, vertices=40, location=(BX + 1.5, -3.6, .035)); o = bpy.context.object; link(o); o.data.materials.append(M("#f4efe4", var=.08, rough=.95))
    # the bed: head against the back wall, feet toward the camera
    box((BX, 3.3, .7), (4.8, 8.6, 1.0), WD); box((BX, 7.5, 2.4), (5.0, .5, 4.4), WD, bevel=.15); box((BX, -1.0, 1.3), (5.0, .4, 2.2), WD, bevel=.12); box((BX, 3.3, 1.5), (4.4, 8.0, .7), M("#fbf7ee", var=.03), bevel=.2); box((BX, 6.2, 2.05), (3.4, 1.7, .5), M("#ffffff", var=.03), bevel=.22)
    X["blanket"] = box((BX, 2.0, 2.25), (4.7, 5.6, 1.25), M("#e8584a", var=.08, rough=.9), bevel=.3); [box((BX, 2.0 + q * 1.6, 2.88), (4.72, .34, .02), M("#fbf2dc"), bevel=0) for q in (-1, 0, 1)]; box((BX, 4.75, 2.6), (4.72, .5, .5), M("#fbf2dc", var=.04), bevel=.2)
    # window (its sky panel changes with the mood), curtains, a hero poster, a shelf, a nightstand with a lamp
    X["winsky"] = box((BX - 6.6, 8.0, 8.2), (4.4, .1, 5.0), M("#9fd4ff", emit=1.2, fogon=False), bevel=0); [box((BX - 6.6 + q * 2.3, 7.9, 8.2), (.24, .3, 5.4), T) for q in (-1, 0, 1)]; [box((BX - 6.6, 7.9, 8.2 + q * 2.6), (4.9, .3, .24), T) for q in (-1, 0, 1)]; cu = [box((BX - 6.6 + q * 2.9, 7.75, 8.0), (1.1, .14, 6.2), M("#f2c14e", var=.12), bevel=.05) for q in (-1, 1)]; wm(lambda t: [setattr(o, "scale", (1 + .07 * math.sin(t * 1.4 + i * 2), 1, 1)) for i, o in enumerate(cu)]); box((BX - 6.6, 7.7, 11.2), (7.4, .2, .3), WD)
    E = F.empty("poster", (BX + 6.4, 7.95, 8.6)); link(E); X["poster"] = E;  # a shot where his number would half hide it can lift it away (X["poster"].location.z = 60); it comes back every frame
    box((0, 0, 0), (3.6, .06, 5.0), M("#2f6fd0", var=.06), parent=E, bevel=0); box((0, -.02, 0), (3.2, .06, 4.6), M("#8fc8ff", var=.05), parent=E, bevel=0)
    box((0, -.06, .1), (1.2, .06, 1.5), M("#f4f6fa"), parent=E, bevel=.05); box((0, -.06, 1.25), (.8, .06, .8), M("#e8b890"), parent=E, bevel=.1); box((0, -.07, 1.62), (.86, .06, .3), M("#d0a040"), parent=E, bevel=.05); mesh([(-.6, -.05, .8), (.6, -.05, .8), (1.1, -.05, -1.3), (-1.1, -.05, -1.3)], [(0, 1, 2, 3)], M("#2f6fd0"), parent=E); [box((sx * .35, -.06, -1.1), (.5, .06, 1.2), M("#2f6fd0"), parent=E, bevel=.04) for sx in (-1, 1)]
    text("CAPTAIN BRIGHT", (0, -.08, -1.98), .3, M("#14306e", var=.02), (90, 0, 0), ext=.02).parent = E; mesh([(.0 + .22 * (1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5), -.1, .25 + .22 * (1 if k % 2 == 0 else .42) * math.cos(k * math.pi / 5)) for k in range(10)], [tuple(range(10))], M("#f2c14e"), parent=E)
    box((BX + 6.4, 7.6, 4.6), (4.0, 1.0, .16), WD); cyl((BX + 5.4, 7.5, 4.68), (BX + 5.4, 7.5, 4.9), .34, .28, M("#e8b84a", rough=.3, metal=.7), 14); cyl((BX + 5.4, 7.5, 4.9), (BX + 5.4, 7.5, 5.3), .08, .08, M("#e8b84a", rough=.3, metal=.7), 8); blob((BX + 5.4, 7.5, 5.52), (.3, .3, .26), M("#e8b84a", rough=.3, metal=.7), 1, None, .02, 2); sign("NICEST KID", (BX + 5.4, 7.14, 4.42), .12, 0, (1.3, .26), "#f4efe2", "#2a1a10")
    [box((BX + 6.6 + k * .36, 7.5, 5.14 + (k % 2) * .06), (.3, .7, .9 + (k % 2) * .12), M(("#d8483a", "#3f7fd0", "#8fd36a", "#f2c14e")[k], var=.08)) for k in range(4)]
    box((BX - 3.9, 6.8, 1.3), (1.9, 1.8, 2.6), WD); cyl((BX - 3.9, 6.8, 2.6), (BX - 3.9, 6.8, 3.5), .12, .1, M("#e8e2d2"), 8); cyl((BX - 3.9, 6.8, 3.4), (BX - 3.9, 6.8, 4.3), .7, .4, M("#ffe9a8", emit=.9, fogon=False), 16)
    box((BX + 8.6, 2.0, 2.2), (3.2, 2.2, .2), WD); [box((BX + 8.6 + sx * 1.4, 2.0 + sy * .9, 1.1), (.2, .2, 2.2), WD) for sx in (-1, 1) for sy in (-1, 1)]; C = F.empty("toycart", (BX + 8.4, 2.0, 2.3)); link(C); C.scale = (.42,) * 3; C.rotation_euler = (0, 0, .5); cart_mesh(C, "#d0d4dc")
    # (motion upgrade) a lived-in room: toys on the floor (clear of where he stands), a globe that turns on the desk; the curtains breathe
    [box((BX + x, y, z), (.6, .6, .6), M(c, var=.06), rot=r_, bevel=.06) for x, y, z, c, r_ in ((-4.8, -1.9, .3, "#d8483a", .2), (-4.1, -1.7, .3, "#3f7fd0", -.3), (-4.45, -1.8, .9, "#f2c14e", .5))]; b_ = _sphere((BX - 6.6, 1.4, .5), .5, M("#8fd36a", rough=.4, var=.05), 14); link(b_)
    tb = M("#b9824e", var=.12, rough=.95); blob((BX - 8.9, 5.9, .7), (.62, .52, .7), tb, 1, None, .08, 2); blob((BX - 8.9, 5.8, 1.62), .44, tb, 2, None, .06, 2); [blob((BX - 8.9 + sx * .36, 5.8, 2.0), .17, tb, 3, None, .05, 1) for sx in (-1, 1)]; blob((BX - 8.9, 5.42, 1.56), (.18, .1, .14), M("#f4e8d0"), 4, None, .03, 1)  # a teddy bear in the corner
    cyl((BX + 9.8, 6.6, 0), (BX + 9.8, 6.6, 1.6), .4, .4, M("#f4f6fa", var=.03), 12); cyl((BX + 9.8, 6.6, 1.6), (BX + 9.8, 6.6, 2.5), .4, .02, M("#d8483a"), 12); [box((BX - 3.0, y, .12), (.42, .8, .22), M("#3f7fd0", var=.06), bevel=.08) for y in (.5, -.3)]
    [box((BX - 8.8, -2.6, .12 + k * .22), (1.3 - k * .1, .95, .2), M(("#d8483a", "#8fd36a", "#f2c14e")[k], var=.06), rot=.25 * k, bevel=.03) for k in range(3)]
    cyl((BX + 9.4, 2.5, 2.3), (BX + 9.4, 2.5, 2.6), .3, .1, M("#e8b84a", rough=.3, metal=.7), 10); Eg = F.empty("globe", (BX + 9.4, 2.5, 3.05)); link(Eg); g_ = _sphere((0, 0, 0), .5, M("#3f8fe8", rough=.4, var=.04), 16); link(g_); g_.parent = Eg; [blob((.42 * math.cos(q), .42 * math.sin(q), z), (.2, .2, .16), M("#6fd04a", var=.1), k, Eg, .3, 1) for k, (q, z) in enumerate(((0, .15), (2.2, -.1), (4.1, .2)))]; wm(lambda t: setattr(Eg.rotation_euler, "z", t * .9))
def build_corr():
    F.CUR[0] = "corr"; W = M("#aed9f2", var=.04, scale=.3); T = TRIM(); quad(CX - 44, -40, CX + 44, 6, checker("#efe0b6", "#7cbcff", .42), -.02); box((CX, 5.3, 10), (90, .6, 20), W, bevel=0); box((CX - 30.3, -10, 10), (.6, 60, 20), W, bevel=0); box((CX + 34.3, -10, 10), (.6, 60, 20), W, bevel=0)
    DOOR = CX - 12.0; r = random.Random(3)
    for i in range(34):
        x = CX - 28.5 + i * 1.62
        if abs(x - DOOR) < 3.2: continue
        c = ("#ff7a2a", "#ffc62a", "#ff5a4a", "#2f8fff")[i % 4]; box((x, 4.5, 3.3), (1.52, 1.2, 6.6), M(c, rough=.45, var=.05), bevel=.04); [box((x, 3.88, 5.6 - k * .22), (.9, .04, .08), M("#22386a"), bevel=0) for k in range(3)]; box((x + .5, 3.86, 3.4), (.1, .08, .5), M("#d0d4dc", metal=.6, rough=.3)); box((x, 3.88, 1.0), (.9, .04, .08), M("#22386a"), bevel=0)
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
    # (motion upgrade) a used hallway: backpacks by the lockers, the janitor's bucket and mop near the wet floor, plants at the ends, papers on the floor; the clock's hand ticks
    [box((CX + x, 3.55, .7), (1.1, .6, 1.3), M(c, var=.08), rot=r_, bevel=.16) for x, c, r_ in ((-24.5, "#d8483a", .2), (1.6, "#8a5ae0", -.15), (19.4, "#22b8a8", .3))]; cyl((CX + 8.2, 3.1, 0), (CX + 8.2, 3.1, 1.1), .5, .6, M("#f2c81e", rough=.5, var=.04), 12); cyl((CX + 8.3, 3.2, .3), (CX + 8.8, 3.75, 4.6), .06, .06, M("#b9824e"), 6); blob((CX + 8.3, 3.2, .4), (.4, .4, .3), M("#e4e6ea", var=.1), 3, None, .2, 1)
    potplant(CX + 31.6, 2.6, 1.3); potplant(CX - 27.8, 2.8, 1.3); [box((CX + x, y, .03), (.7, .9, .02), M("#ffffff", var=.03), rot=r_, bevel=0) for x, y, r_ in ((-6.5, -2.6, .5), (5.5, -1.8, -.7), (21, -.8, 1.2))]
    hd = mesh([(-.03, 0, 0), (.03, 0, 0), (.03, 0, .75), (-.03, 0, .75)], [(0, 1, 2, 3)], M("#d8362e"), loc=(CX + 7, 4.66, 12.6)); wm(lambda t: setattr(hd.rotation_euler, "y", math.radians(6 * int(t))))
def build_lunch():
    F.CUR[0] = "lunch"; W = M("#ffc94a", var=.04, scale=.3); T = TRIM(); ST = M("#c9ced8", metal=.5, rough=.3, var=.04); quad(LX - 44, -40, LX + 44, 12, checker("#efe2bc", "#4fd0c0", .4), -.02); box((LX, 11.3, 10), (90, .6, 20), W, bevel=0); [box((LX + s * 36, -10, 10), (.6, 60, 20), W, bevel=0) for s in (-1, 1)]; box((LX, 10.95, 1.6), (90, .2, 3.2), M("#4aa392", var=.05), bevel=0)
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
    # (motion upgrade) milk and apples on the tables, fruit pictures and a ticking clock on the back wall
    for x, y in X["tables"]:
        for q, dx in enumerate((-4.7, 4.5, 1.9)): box((x + dx, y - .35 + .2 * q, 2.85), (.34, .34, .6), M(("#ffffff", "#bfe6ff", "#ffe9a8")[q], var=.04), rot=.4 * q, bevel=.04); blob((x + dx + .6, y - .2, 2.72), .19, M(("#e8483a", "#8fd36a", "#e8483a")[q], var=.1), q, None, .06, 1)
    for i, (x, c) in enumerate(((1.2, "#e8483a"), (6.4, "#f2c14e"))): box((LX + x, 10.94, 9.4), (3.4, .1, 3.4), M("#fff6dc", var=.04), bevel=.05); box((LX + x, 10.98, 9.4), (3.8, .1, 3.8), M("#9a6a3c", var=.1), bevel=.05); blob((LX + x, 10.84, 9.3), (1.0, .12, 1.0 if i == 0 else .5), M(c, var=.1), i, None, .12, 2); box((LX + x + .1, 10.84, 10.4 if i == 0 else 9.9), (.12, .08, .5), M("#3f8a3c"), bevel=.02)
    cyl((LX - 18.6, 10.9, 12.4), (LX - 18.6, 10.75, 12.4), 1.0, 1.0, M("#fffdf4"), 24); hd = mesh([(-.03, 0, 0), (.03, 0, 0), (.03, 0, .8), (-.03, 0, .8)], [(0, 1, 2, 3)], M("#d8362e"), loc=(LX - 18.6, 10.7, 12.4)); wm(lambda t: setattr(hd.rotation_euler, "y", math.radians(6 * int(t))))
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
    hd = F.empty("cathead", (0, -.18, .76)); link(hd); hd.parent = c_; tl = F.empty("cattail", (.1, .7, .2)); link(tl); tl.parent = c_; X["cat_"] = dict(head=hd, tail=tl, eyes=[])  # (motion upgrade) his head and tail turn on their own pivots and his eyes can close: kitty() acts with them
    for o in list(c_.children):
        if o.type != "MESH": continue
        c = V(o.location) + sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
        if c.y < -.28 and c.z > .7:
            o.location = V(o.location) - V(hd.location); o.parent = hd
            if abs(abs(c.x) - .17) < .03 and abs(c.z - .98) < .05: X["cat_"]["eyes"].append(o)
        elif c.y > .8 and c.z < .4: o.location = V(o.location) - V(tl.location); o.parent = tl
    e = col("catcape"); cm = M("#d8362e", var=.06, rough=.8)
    # the cape lies flat over his back (clear of it: his back is .72 high), then falls behind him; the word is on the flat part, read from behind and above
    mesh([(-.4, -.14, .80), (.4, -.14, .80), (.6, .84, .775), (-.6, .84, .775), (.68, 1.14, .34), (-.68, 1.14, .34), (-.56, -.1, .46), (-.78, .9, .36), (.56, -.1, .46), (.78, .9, .36)], [(0, 1, 2, 3), (3, 2, 4, 5), (0, 3, 7, 6), (1, 8, 9, 2), (3, 5, 7), (2, 9, 4)], cm, parent=e); box((0, -.16, .76), (.7, .12, .1), cm, parent=e, bevel=.03); box((0, -.24, .64), (.14, .08, .12), M("#f2c14e", rough=.3, metal=.6), parent=e, bevel=.02)
    text("HENCHMAN", (0, .38, .796), .15, M("#fff6dc", emit=.9, fogon=False), (1.5, 0, 180), ext=.004).parent = e
    F.CUR[0] = None
# ================================================================= THE MOTION KIT (every episode inherits it): gestures, talk acting, life, the cat's acting, game-style FX, world motion
# Rules it keeps: cheap per-frame maths only (no sims), a pool of about 90 small bright meshes for all FX, nothing over a face, and no state that alternates faster than 0.3 s.
_s = math.sin
def _c(v, a, b): return max(a, min(b, v))
SK = ("dz", "sq", "dx", "dy", "yaw")  # extra pose keys act() understands: sq = squash (0.1 = 10 % shorter, feet stay down), dx/dy = a step to the own left / backward, yaw = a twist
def pfull(p=None): q = dict(cast.REST, sq=0.0, dx=0.0, dy=0.0, yaw=0.0); q.update(p or {}); return q
def pblend(p, tgt, w):
    """move pose p toward the keys of tgt by weight w (w < 0 = anticipation, w > 1 = overshoot); '+key' entries are added on top instead"""
    for k, v in tgt.items():
        add = k[0] == "+"; k = k[1:] if add else k; a = p.get(k, 0.0 if k in SK else (0, 0, 0)); u = _c(w, 0, 1) if add else w
        if isinstance(v, tuple): p[k] = tuple(x + y * u for x, y in zip(a, v)) if add else tuple(x + (y - x) * u for x, y in zip(a, v))
        else: p[k] = a + v * u if add else a + (v - a) * u
    return p
def _env(u, dur=None, ant=.07, rise=.2, fall=.25):  # 4 frames of anticipation (the pose dips the other way), an overshoot, a settle; with dur it lets go again
    if u <= 0: return 0.0
    if u < ant: return -.16 * _s(math.pi * u / ant)
    w = back((u - ant) / rise)
    return w * (1 - ez((u - dur) / fall)) if dur is not None else w
GEST = {}
def gesture(dur=None, raw=False):
    def d(f): GEST[f.__name__] = (f, dur, raw); return f
    return d
@gesture()
def wave(u, side="R", f=11, hi=158): m = 1 if side == "R" else -1; return {"a" + side: (hi, 26 + 14 * _s(u * f), 0), "+head": (-2, 0, 3 * m), "+lean": (0, 0, -2 * m)}
@gesture()
def point(u, side="R", up=86, inn=4): return {"a" + side: (up, 4, inn), "+lean": (4, 0, 0)}
@gesture(.8)
def shrug(u): return {"aL": (16, 46, 0), "aR": (16, 46, 0), "+head": (-3, 0, 7), "dz": .1}
@gesture()
def facepalm(u, side="R"): return {"a" + side: (128, 0, 26), "+head": (22, 0, 0), "+lean": (5, 0, 0)}
@gesture()
def hips(u): return {"aL": (-10, 36, 0), "aR": (-10, 36, 0), "+lean": (-3, 0, 0), "+head": (-4, 0, 0)}
@gesture(raw=True)
def cheer(u, n=1, h=.9, per=.62, arms=True):  # a jump: crouch, air, squash on landing
    i = min(n - 1, int(u / per)); v = u - i * per; p = {"aL": (165, 22, 0), "aR": (165, 22, 0)} if arms else {}
    if v < .1: p.update(dz=0.0, sq=.1 * _s(math.pi * v / .2))
    elif v < .46: x = (v - .1) / .36; p.update(dz=4 * h * x * (1 - x), sq=-.06 * _s(math.pi * x))
    else: x = v - .46; p.update(dz=0.0, sq=.14 * math.exp(-x * 13) * math.cos(x * 28))
    return p
@gesture(raw=True)
def hop(u, h=.3, per=.4, n=99):  # small excited bounces
    i = int(u / per); v = (u - i * per) / per
    if i >= n: return {"dz": 0.0}
    return {"dz": 4 * h * v * (1 - v), "sq": .07 * (1 - v / .16) if v < .16 else -.03 * _s(math.pi * v)}
@gesture(.45)
def flinch(u, up=62, out=28, inn=0, back_=1.0): return {"aL": (up, out, inn), "aR": (up, out, inn), "+lean": (-13 * back_, 0, 0), "+head": (-7, 0, 0), "dy": .28 * back_, "sq": .04}  # (in a close shot: up=70, out=0, inn=28 keeps both hands inside the frame, in front of the chest)
@gesture()
def cower(u): return {"aL": (146, 8, 0), "aR": (146, 8, 0), "+lean": (17, 0, 0), "+head": (18, 0, 0), "sq": .09, "dx": .025 * _s(u * 30)}
@gesture()
def slump(u): return {"aL": (2, 3, 0), "aR": (2, 3, 0), "+lean": (11, 0, 0), "+head": (22, 0, 0), "sq": .035}
@gesture(.9)
def nod(u, f=10.5, a=11): k = max(0, _s(u * f)); return {"+head": (a * k, 0, 0), "+lean": (2 * k, 0, 0)}
@gesture(1.0)
def shake(u, f=11, a=20): return {"+head": (0, a * _s(u * f), 0)}
@gesture(raw=True)
def take(u, a=40):  # double take: a look, away again, then the whole body whips back to it
    y = a * (ez(u / .14) - ez((u - .26) / .12) + back((u - .5) / .16)); k = ez((u - .5) / .12); return {"+head": (-5 * k, y, 0), "+lean": (5 * k, 0, 0), "sq": -.03 * k}
@gesture()
def look(u, a=28, f=3.2): return {"+head": (0, a * _s(u * f), 0)}
@gesture()
def laugh(u, f=9.5, arms=True): b = abs(_s(u * f)); return {**({"aL": (38, -14, 0), "aR": (38, -14, 0)} if arms else {}), "+lean": (-8 + 4 * b, 0, 2 * _s(u * f)), "+head": (-12 + 5 * b, 0, 3 * _s(u * f * 2)), "dz": .07 * b, "sq": .03 * b}
@gesture()
def giggle(u, f=12): b = abs(_s(u * f)); return {"aL": (40, -16, 0), "aR": (100, 0, 24), "+lean": (5, 0, 3 * _s(u * f)), "+head": (7, 0, 6 * _s(u * f)), "dz": .05 * b, "sq": .03 * b}
@gesture()
def sneak(u, f=5): w = u * f; return {"aL": (52, 0, 14), "aR": (52, 0, 14), "lL": (34 * max(0, _s(w)), 0, 0), "lR": (34 * max(0, -_s(w)), 0, 0), "+lean": (13, 0, 2 * _s(w)), "+head": (-9, 12 * _s(w * .5), 0), "dz": .05 * abs(_s(w))}
@gesture(.5)
def stumble(u): return {"aL": (70 + 40 * _s(u * 22), 40, 0), "aR": (40 - 40 * _s(u * 22), 44, 0), "lL": (-28, 0, 0), "+lean": (24, 0, 5), "+head": (-10, 0, 0)}
@gesture()
def clap(u, f=13): b = abs(_s(u * f)); return {"aL": (74, 0, 26 + 12 * b), "aR": (74, 0, 26 + 12 * b), "+head": (-3, 0, 0), "dz": .03 * b}
@gesture()
def salute(u): return {"aR": (150, 0, 18), "+head": (-4, 0, 0), "+lean": (-2, 0, 0)}
@gesture()
def dance(u, f=7.5): s = _s(u * f); return {"aL": (24, 34 + 30 * s, 0), "aR": (24, 34 - 30 * s, 0), "+lean": (0, 0, 7 * s), "+head": (0, 0, -6 * s), "yaw": 9 * s, "dz": .07 * abs(s)}  # emote 1: the side-to-side swing
@gesture()
def pump(u, f=8): s = _s(u * f); return {"aL": (100 + 58 * s, 16, 0), "aR": (100 - 58 * s, 16, 0), "lL": (20 * max(0, s), 0, 0), "lR": (20 * max(0, -s), 0, 0), "+head": (0, 0, 6 * s), "dz": .09 * abs(s), "yaw": -8 * s}  # emote 2: fist pumps and kicks
@gesture()
def bow(u, a=46): return {"aL": (-20, 6, 0), "aR": (-20, 6, 0), "+lean": (a, 0, 0), "+head": (14, 0, 0)}
@gesture()
def think(u): return {"aR": (112, 0, 28), "+head": (-6, 10, 5)}
@gesture()
def armsup(u, a=160, out=22): return {"aL": (a, out, 0), "aR": (a, out, 0)}
@gesture()
def tremble(u): return {"dx": .03 * _s(u * 34), "+head": (0, 0, 1.2 * _s(u * 29))}
@gesture()
def pose(u, **k): return k  # any pose, with the same anticipation / overshoot / settle
def do(t, base=None, *beats):
    """ACTING. Start from `base` (a pose dict or a keyed list) and play gestures on it: beats = (t0, name[, kwargs[, dur]]), names in GEST
    (wave point shrug facepalm hips cheer hop flinch cower slump nod shake take look laugh giggle sneak stumble clap salute dance pump bow think armsup tremble pose)"""
    p = pfull(keyed(base, t) if isinstance(base, list) else base)
    for b in beats:
        f, dur, raw = GEST[b[1]]; kw = (b[2] if len(b) > 2 else None) or {}; dur = b[3] if len(b) > 3 else dur; u = t - b[0]
        if u <= 0: continue
        pblend(p, f(u, **kw), (ez(u / .08) * ((1 - ez((u - dur) / .25)) if dur is not None else 1)) if raw else _env(u, dur))
    return p
def say(p, words, amp=1.0, side="R", hand=True):
    """TALK ACTING for a line the narrator quotes: a head-bob on every word (words = the film-clock times of its words, baked in the shots file) and a small hand beat"""
    a = X["abs"]; p = pfull(p)
    if not words or a < words[0] - .12 or a > words[-1] + .5: return p
    on = ez((a - words[0] + .12) / .12) * (1 - ez((a - words[-1] - .25) / .25)); k = max([_s(math.pi * (a - w) / .28) for w in words if 0 <= a - w < .28] or [0.0]); pblend(p, {"+head": (9 * k * amp, 6 * _s((a - words[0]) * 5.2) * amp, 0), "+lean": (2.5 * k * amp, 0, 0), "+sq": .02 * k}, on)
    if hand: pblend(p, {"a" + side: (46 + 22 * k, 8, 12)}, on)
    return p
def beat(words, w=.28):  # a 0..1 pulse on every word of a quoted line (film clock)
    a = X["abs"]; return max([_s(math.pi * (a - x) / w) for x in words if 0 <= a - x < w] or [0.0])
def mspeak(words):  # the machine "says" a line: the text on its screen swells and its eye dips on every word
    k = beat(words)
    if "scr" in X: X["scr"].scale = (1 + .07 * k,) * 3; X["eye"].location.z -= .12 * k
def life(p, sd):  # weight shift and visible breathing, on the film clock
    a = X.get("abs", 0); w = _s(a * .85 + sd * 1.7); b = _s(a * 2.3 + sd); p["lean"] = (p["lean"][0], p["lean"][1], p["lean"][2] + 1.5 * w); p["head"] = (p["head"][0], p["head"][1], p["head"][2] - 1.1 * w); p["sq"] = p.get("sq", 0) + .010 * b
    p["aL"] = (p["aL"][0], p["aL"][1] + 1.2 * b, p["aL"][2]); p["aR"] = (p["aR"][0], p["aR"][1] + 1.2 * b, p["aR"][2]); return p
# ---------------------------------------------------------------- FX: a small pool of bright meshes, parked under the floor, placed after the shot has set its camera
def build_fx():
    F.CUR[0] = "fx"; W = M("#ffffff", emit=1.1, fogon=False); P = X["fx"] = {}; st = lambda q: [(_s(k * math.pi / 4) * (1 if k % 2 == 0 else q), math.cos(k * math.pi / 4) * (1 if k % 2 == 0 else q), 0) for k in range(8)]
    def bub(i):
        E = F.empty("bubble", (0, 0, -80)); link(E); box((0, 0, -.03), (1.22, 1.12, .04), M("#1c1a22", var=.02, fogon=False), bevel=.2, parent=E); box((0, 0, 0), (1.08, .98, .06), W, bevel=.2, parent=E)
        tl = mesh([(-.3, -.42, 0), (.06, -.42, 0), (-.46, -.86, 0)], [(0, 1, 2)], W, parent=E); t_ = text("!", (0, -.02, .05), .78, X["ink"]["red"], (0, 0, 0), ext=.02); t_.parent = E; return (E, t_, tl)
    P["bubble"] = [bub(i) for i in range(3)]; P["star"] = [mesh(st(.3), [tuple(range(8))], X["glow"]["gold" if i % 3 else "white"]) for i in range(14)]
    P["drop"] = [blob((0, 0, 0), (.07, .07, .13), M("#8fd4ff", emit=.9, fogon=False), i, None, .05, 1) for i in range(6)]; P["puff"] = [blob((0, 0, 0), .5, M("#fbf3e2", emit=.55, var=.03, fogon=False), i, None, .22, 2) for i in range(12)]
    P["line"] = [mesh([(-.8, -.03, 0), (.8, -.012, 0), (.8, .012, 0), (-.8, .03, 0)], [(0, 1, 2, 3)], W) for i in range(8)]
    P["conf"] = [mesh([(-.09, -.06, 0), (.09, -.06, 0), (.09, .06, 0), (-.09, .06, 0)], [(0, 1, 2, 3)], M(("#ff5a4a", "#f2c14e", "#4aa3df", "#8fd36a", "#b07af0", "#ffffff")[i % 6], emit=.7, fogon=False)) for i in range(64)]
    P["leaf"] = [mesh([(-.16, 0, 0), (0, -.09, 0), (.16, 0, 0), (0, .09, 0)], [(0, 1, 2, 3)], M(("#6fd04a", "#f2a03a", "#e8c84a")[i % 3], emit=.3, var=.05)) for i in range(5)]
    def bird(i):
        E = F.empty("bird", (0, 0, -80)); link(E); m = M("#34425e", var=.04, emit=.1); blob((0, 0, 0), (.22, .5, .2), m, i, E, .08, 1); return (E, [mesh([(0, -.26, 0), (sx * 1.2, .05, 0), (0, .26, 0)], [(0, 1, 2)], m, parent=E) for sx in (-1, 1)])
    P["bird"] = [bird(i) for i in range(3)]
    def fg(i):
        E = F.empty("fg", (0, 0, -80)); link(E)
        if i == 0: [blob((_s(k * 2.1) * .5, 0, k * .42 - .8), (.5, .2, .42), M(("#3f9a4a", "#4aa850")[k % 2], var=.2, emit=.15), k, E, .3, 2) for k in range(5)]
        else: box((0, 0, 0), (.5, .2, 7), M(("#3f7fd0", "#d8b04a")[i - 1], rough=.4, var=.04), parent=E, bevel=.08)
        return E
    P["fg"] = [fg(i) for i in range(3)]; X["fxall"] = [o[0] if isinstance(o, tuple) else o for L in P.values() for o in L]; F.CUR[0] = None
def _take(kind): i = X["fxn"].get(kind, 0); X["fxn"][kind] = i + 1; L = X["fx"][kind]; return L[i] if i < len(L) else None
def fx(kind, **k): X["fxq"].append((kind, k))
def bubble(r, txt="!", t=0.0, t0=0.0, dur=None, side=1, col=None, up=1.15, out=1.5, s=1.0):
    """an emote bubble beside a head ("!", "?", "..."): pops in at t0, sits to the side of the face (side 1 = screen right), under the height of a rank badge"""
    if t >= t0 and (dur is None or t < t0 + dur + .15): fx("bubble", r=r, txt=txt, u=t - t0, dur=dur, side=side, col=col or {"!": "red", "?": "blue"}.get(txt, "grey"), up=up, out=out, s=s)
def sweat(r, t, t0=0.0, side=1, n=2):
    if t >= t0: fx("sweat", r=r, u=t - t0, side=side, n=n)
def sparkle(p, t, n=4, rad=1.0, seed=0, s=1.0): fx("sparkle", p=V(p), t=t, n=n, rad=rad, seed=seed, s=s)  # slow twinkles round a point
def burst(p, age, n=6, rad=1.4, s=1.0, half=True):
    if 0 <= age < .55: fx("burst", p=V(p), age=age, n=n, rad=rad, s=s, half=half)  # stars that fly out and fade (half: only upward, to stay off a face below)
def puff(p, age, s=1.0):
    if 0 <= age < .45: fx("puff", p=V(p), age=age, s=s)  # a dust puff
def speed(r, t, n=4, back=None): fx("speed", r=r, t=t, n=n, back=back)  # speed lines behind a runner
def confetti(p, age, n=24, seed=0, spread=2.4, up=6.0):
    if 0 <= age < 2.6: fx("conf", p=V(p), age=age, n=n, seed=seed, spread=spread, up=up)
def fgpass(t, T, side=1, kind=0, y0=-.2, depth=2.6, a=1.1, b=.72): fx("fg", u=t / T, side=side, which=kind, y0=y0, depth=depth, a=a, b=b)  # something soft slides past the edge of the lens (parallax)
def _fx(setname):
    c, tg = X["loc"], X["tg"]; fw = (tg - c).normalized(); rt = fw.cross(V((0, 0, 1))).normalized(); up = rt.cross(fw); a = X["abs"]; ln = R["cam"].data.lens
    for f in FAR.get(setname, ()): f(a, X.get("wide", False), c, tg, fw, rt, up)
    if not X["fxq"] and not X["fxn"]: return
    F.COL["fx"].hide_render = False; bb = lambda o, pos, spin=0.0: (setattr(o, "location", pos), setattr(o, "rotation_euler", (c - pos).to_track_quat("Z", "Y").to_euler()), o.rotation_euler.rotate_axis("Z", spin))
    def head(r): return (r.neck.matrix_world.translation.copy(), r.root.scale.x) if hasattr(r, "neck") else (V(r), 1.0)
    for kind, k in X["fxq"]:
        if kind == "bubble":
            o = _take("bubble")
            if not o: continue
            E, tx, tl = o; p, s = head(k["r"]); u = k["u"]; g = back(u / .2) * ((1 - ez((u - k["dur"]) / .15)) if k["dur"] else 1); pos = p + rt * k["side"] * k["out"] * s + V((0, 0, (k["up"] + .06 * _s(u * 5)) * s))
            bb(E, pos, math.radians(-7 * k["side"] + 6 * _s(u * 16) * max(0, 1 - u / .45))); E.scale = (max(.001, g) * .95 * s * k["s"],) * 3; tx.data.body = k["txt"]; tx.data.materials[0] = X["ink"][k["col"]]; tx.data.size = .78 if len(k["txt"]) < 2 else .46; tl.scale.x = k["side"]
        elif kind == "sweat":
            p, s = head(k["r"])
            for i in range(k["n"]):
                o = _take("drop"); ph = (k["u"] * 1.5 + i * .5) % 1.0
                if o: o.location = p + rt * k["side"] * (.74 + .6 * ph) * s + V((0, 0, (1.5 + .3 * ph - 1.5 * ph * ph) * s)) - fw * .75 * s; o.scale = (s * (1.1 - .6 * ph),) * 3; o.rotation_euler = (0, 0, 0)
        elif kind == "sparkle":
            for i in range(k["n"]):
                o = _take("star"); q = k["seed"] * 1.7 + i * 2.399; g = max(0.0, _s(k["t"] * 4.2 + i * 1.9 + k["seed"]))
                if o: bb(o, k["p"] + (rt * math.cos(q) + up * _s(q)) * k["rad"] * (.6 + .2 * ((i * 7 + k["seed"]) % 3)), k["t"] * 1.2 + i); o.scale = (max(.001, .3 * k["s"] * g),) * 3
        elif kind == "burst":
            e = k["age"] / .55
            for i in range(k["n"]):
                o = _take("star"); q = math.pi * (i + .5) / k["n"] if k["half"] else 2 * math.pi * i / k["n"]
                if o: bb(o, k["p"] + (rt * math.cos(q) + up * _s(q)) * k["rad"] * (.45 + .55 * (1 - (1 - e) ** 2)), e * 3 + i); o.scale = (max(.001, .34 * k["s"] * (1 - e)),) * 3
        elif kind == "puff":
            e = k["age"] / .45
            for i in range(3):
                o = _take("puff"); q = i * 2.1 + k["p"].x
                if o: o.location = k["p"] + V((math.cos(q), _s(q), 0)) * (.15 + .5 * e) * k["s"] + V((0, 0, (.1 + .5 * e) * k["s"])); o.scale = (max(.001, k["s"] * (.45 + .6 * e) * (1 - e * e)),) * 3
        elif kind == "speed":
            r = k["r"]; v = X["vel"].get(r.who, (0, 0, 0)); d = V((v[0], v[1], 0)); s = r.root.scale.x
            if d.length < 1.0 and k["back"] is None: continue
            d = V(k["back"]).normalized() if k["back"] is not None else -d.normalized(); p = r.root.matrix_world.translation
            for i in range(k["n"]):
                o = _take("line"); ph = (k["t"] * 2.2 + i * .31) % 1.0
                if o: o.location = p + d * (1.3 + 2.2 * ph) * s + V((0, 0, (.9 + ((i * 1.37) % 3.4)) * s)); o.rotation_euler = d.to_track_quat("X", "Z").to_euler(); o.scale = (s * (1.2 - .7 * ph), 1.6 * s, 1); o.rotation_euler.rotate_axis("X", math.radians(90) if abs(fw.z) < .5 else 0)
        elif kind == "conf":
            g = random.Random(k["seed"]); e = k["age"]
            for i in range(k["n"]):
                o = _take("conf"); vx, vy, vz, ph = g.uniform(-1, 1) * k["spread"], g.uniform(-1, 1) * k["spread"], k["up"] * g.uniform(.55, 1), g.uniform(0, 6); dr = (1 - math.exp(-e * 1.6)) / 1.6; z = vz * dr - 2.6 * max(0, e - .3) ** 1.5
                if o and z > -4: o.location = k["p"] + V((vx * dr + .2 * _s(e * 5 + ph), vy * dr, z)); o.rotation_euler = (e * 5 + ph, e * 4 + ph * 2, ph); o.scale = (1.5,) * 3
        elif kind == "fg":
            E = X["fx"]["fg"][k["which"]]; d = k["depth"]; hw, hh = d * 10.125 / ln, d * 18 / ln; pos = c + fw * d + rt * k["side"] * hw * (k["a"] + (k["b"] - k["a"]) * k["u"]) + up * k["y0"] * hh; bb(E, pos); E.scale = (d * .3,) * 3
def sky_life(ox, oy, axis):
    """birds cross the sky and a few leaves fall, far behind the subject and only in wide shots (never behind a close-up's face)"""
    def f(a, wide, c, tg, fw, rt, up):
        if not wide: return
        F.COL["fx"].hide_render = False
        for i, (E, wings) in enumerate(X["fx"]["bird"]):
            u = ((a * 6.5 + i * 41) % 130) - 65; d = 58 + i * 11; z = 17 + 2.5 * i + 1.5 * _s(a * .6 + i); E.location = (ox + u, oy + d, z) if axis == "y" else (ox - d, oy + u, z); E.rotation_euler = (0, 0, math.radians(-90 if axis == "y" else 0)); E.scale = (1.5,) * 3
            for w, sx in zip(wings, (-1, 1)): w.rotation_euler = (0, math.radians(sx * 34 * _s(a * 9 + i * 2)), 0)
        for i, o in enumerate(X["fx"]["leaf"]):
            h = ((a * .9 + i * 1.7) % 6); pos = V((tg.x, tg.y, 0)) + V((fw.x, fw.y, 0)).normalized() * (3.5 + 1.6 * i) + V((rt.x, rt.y, 0)) * (((i * 3.7) % 5) - 2.5 + .5 * _s(a * 1.9 + i)) * 1.6 + V((0, 0, 7.5 - 1.25 * h)); o.location = pos; o.rotation_euler = (a * 2.1 + i, a * 1.3 + i * 2, i); o.scale = (1.3,) * 3
    return f
# ---------------------------------------------------------------- WORLD MOTION: every set registers small per-frame movers (film clock), so something always moves behind the action
WM = {}; FAR = {}
def wm(f, far=False): (FAR if far else WM).setdefault(F.CUR[0], []).append(f); return f
def world(setname, a):
    for f in WM.get(setname, ()): f(a)
_tree0 = tree
def tree(x, y, s=1, *a, **k):  # trees sway
    P = _tree0(x, y, s, *a, **k); sd = x * .37 + y * .11; wm(lambda t: setattr(P, "rotation_euler", (math.radians(1.7 * _s(t * 1.1 + sd)), math.radians(1.4 * _s(t * .83 + sd * 2)), 0))); return P
def flag(o, amp=12, f=3.1, ph=0.0): wm(lambda t: setattr(o.rotation_euler, "x", math.radians(amp * _s(t * f + ph)))); return o  # a pennant flutters about its top edge
def car(x, y, rot, col, s=1.0):
    """a low-poly game car (parked, or moved by a shot): the nose points to -y at rot 0"""
    E = F.empty("car", (x, y, 0)); link(E); E.rotation_euler = (0, 0, math.radians(rot)); E.scale = (s,) * 3; m = M(col, rough=.35, var=.04); box((0, 0, 1.05), (2.3, 5.0, 1.1), m, parent=E, bevel=.22); box((0, .35, 2.0), (2.05, 2.7, .95), m, parent=E, bevel=.25); box((0, .35, 2.02), (2.12, 2.2, .62), M("#bfe6ff", rough=.15, var=.03), parent=E, bevel=.05); box((0, -1.02, 2.0), (1.8, .1, .6), M("#bfe6ff", rough=.15), parent=E, bevel=.03)
    [box((sx * .72, -2.52, 1.12), (.42, .08, .26), M("#fff6c8", emit=1.0, fogon=False), parent=E, bevel=.04) for sx in (-1, 1)]; [box((sx * .72, 2.52, 1.16), (.42, .08, .22), M("#ff4a3a", emit=.6, fogon=False), parent=E, bevel=.04) for sx in (-1, 1)]; box((0, -2.56, .66), (2.34, .16, .26), M("#e4e6ea", rough=.3, metal=.5), parent=E, bevel=.05)
    for sx in (-1, 1):
        for yy in (-1.55, 1.55): bpy.ops.mesh.primitive_cylinder_add(radius=.46, depth=.34, vertices=14, location=(sx * 1.08, yy, .46), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; link(o); o.parent = E; o.data.materials.append(M("#22242c"))
    return E
def potplant(x, y, s=1.0, c="#3f9a4a"): cyl((x, y, 0), (x, y, .9 * s), .5 * s, .62 * s, M("#c9704a", var=.08), 12); return blob((x, y, 1.7 * s), (.9 * s, .9 * s, 1.0 * s), M(c, var=.25), int(x * 3 + y) % 40, None, .3, 2)
# ================================================================= the film runner: moods, acting, camera, the frame loop
MOOD = {"hall": dict(hor="#cfe2ff", top="#6fa8ff", amb=1.0, sun=("#fff4e2", 2.5, (.28, .55, -.79)), fog=("#cfe2ff", 90, 420, .07), key=("#fff4e6", .8), rim=("#ffd8c8", .6)),
 "day": dict(hor="#c2e6ff", top="#2a8cf2", amb=.95, sun=("#fff1d6", 3.3, (.3, .55, -.78)), fog=("#d6eaf6", 70, 340, .4), key=("#fff2dc", .5), rim=("#eaf2ff", .6)),
 "town": dict(hor="#c2e6ff", top="#2a8cf2", amb=.95, sun=("#fff1d6", 3.3, (-.55, .3, -.78)), fog=("#d6eaf6", 70, 340, .4), key=("#fff2dc", .5), rim=("#eaf2ff", .6)),
 "room": dict(hor="#d4e8ee", top="#a8cfe0", amb=1.0, sun=("#fff1d6", 2.5, (.3, .5, -.81)), fog=("#d4e8ee", 90, 400, .15), key=("#fff2dc", .7), rim=("#eaf2ff", .5), win="#9fd4ff"),
 "dusk": dict(hor="#f6c9a0", top="#d08a70", amb=.85, sun=("#ffb070", 2.3, (.5, .4, -.6)), fog=("#f0c0a0", 90, 400, .15), key=("#ffe0c0", .7), rim=("#ffb080", .6), win="#ffb070"),
 "night": dict(hor="#3a4a8a", top="#1a2450", amb=.75, sun=("#9db4ff", 1.3, (.3, .5, -.81)), fog=("#33437f", 90, 400, .15), key=("#cfdcff", .7), rim=("#ff6a5a", .9), win="#26386e"),
 "corr": dict(hor="#f6f7ff", top="#eef1ff", amb=.9, sun=("#ffffff", 2.3, (.28, .55, -.79)), fog=("#f2f5ff", 90, 420, .04), key=("#ffffff", 1.05), rim=("#eef2ff", .5)),  # neutral white light: the warm one with the green walls turned skin yellow
 "lunch": dict(hor="#f6ead0", top="#e4d4a8", amb=1.0, sun=("#fff4e2", 2.5, (-.25, .55, -.8)), fog=("#f6ead0", 90, 420, .07), key=("#fff4e6", .8), rim=("#e8f4ff", .5))}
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
def act(who, x, y, rot, t, pose=None, face="neutral", z=0, scale=None, live=True, seed=None, wear=(), tilt=0, pw=None):
    """place a rig. pose: dict, [(t, dict)] keys (degrees) or the result of do(); face: name or [(t, name)]; wear: optional costume pieces; tilt: -90 lies on the back, head toward where the back was.
    Every rig gets life for free: blinks and glances aside (film clock), breathing and weight shifts (live), and follow-through from how it moved over the last 0.16 s (the hair lags, a cape swings out, the body leans into a start and out of a stop)"""
    r = R[who]; p = keyed(pose, t) if isinstance(pose, list) else (pose or {}); sd = seed if seed is not None else len(who); sc_ = scale or SCALE.get(who, 1); p = pfull(alive(p, t, sd) if live else p)
    if live and not tilt: life(p, sd)
    a = math.radians(rot + p["yaw"]); x += (p["dx"] * math.cos(a) - p["dy"] * math.sin(a)) * sc_; y += (p["dx"] * math.sin(a) + p["dy"] * math.cos(a)) * sc_; zz = z + p["dz"]; H = X["hist"]; pre = X.get("pre", 0); vf = vs = vz = af = yr = hyr = 0.0
    if pre: H[pre][who] = (x, y, zz, rot + p["yaw"], p["head"][1]); r.p = p; return r  # a look-back pass only notes where the rig was (nothing is posed, shown or updated: it costs next to nothing)
    r.show(True)
    for n, objs in r.opt.items():
        for o in objs: o.hide_render = n not in wear
    if hasattr(r, "hood"): r.hood(True)
    if who in H[1] and X["hdt"][0] > 1e-4:
        d1, d2 = X["hdt"]; q1 = H[1][who]; q2 = H[2].get(who, q1); v0 = [(u - w) / d1 for u, w in zip((x, y, zz), q1[:3])]; v1 = [(u - w) / (d2 - d1) for u, w in zip(q1[:3], q2[:3])] if d2 - d1 > 1e-4 else v0; X["vel"][who] = v0
        vl = [.4 * u + .6 * w for u, w in zip(v0, v1)]; fx_, fy_ = math.sin(a), -math.cos(a); vf = (vl[0] * fx_ + vl[1] * fy_) / sc_; vs = (vl[0] * math.cos(a) + vl[1] * math.sin(a)) / sc_; vz = vl[2] / sc_; af = ((v0[0] - v1[0]) * fx_ + (v0[1] - v1[1]) * fy_) / d1 / sc_; yr = (rot + p["yaw"] - q1[3]) / d1; hyr = (p["head"][1] - q1[4]) / d1
        if abs(vf) > 9 or abs(vs) > 9: vf = vs = vz = af = 0.0  # a jump in place inside the shot, not a move
        if not tilt: p["lean"] = (p["lean"][0] + _c(af * .35, -6, 6), p["lean"][1], p["lean"][2] + _c(-vs * .8, -4, 4))
    r.pose(p, t); r.place(x, y, rot + p["yaw"], z, sc_); q = p["sq"]
    if hasattr(r, "pw"): powers.animate(r, X.get("abs", t), **(pw or {}))  # the visible power (pw: level, pop, cloak)
    if q: r.root.scale = (sc_ * (1 + .5 * q), sc_ * (1 + .5 * q), sc_ * (1 - q))
    e = r.hairp.rotation_euler; r.hairp.rotation_euler = (e.x + math.radians(_c(-vf * 1.5 + vz * 1.2, -8, 8)), e.y + math.radians(_c(vs * 1.5, -6, 6)), math.radians(_c(-(hyr + yr) * .03, -9, 9))); r.hairp.scale = (1, 1, 1 + _c(-vz * .03, -.05, .08))
    if hasattr(r, "capep"): w = X.get("abs", t); r.capep.rotation_euler = (math.radians(_c(2.5 * _s(w * 2.7 + sd) + vf * 6.5 - vz * 6 + X.get("wind", 0), -3, 62)), math.radians(_c(vs * 5 + 1.5 * _s(w * 1.9), -14, 14)), math.radians(_c(-yr * .05, -14, 14)))
    k = face if isinstance(face, str) else ([v for u, v in face if t >= u] or [face[0][1]])[-1]
    if tilt: r.root.rotation_euler = (math.radians(tilt), 0, math.radians(rot))
    if "+" not in k:
        w = X.get("abs", t); c1 = (w + len(who) * .37) % 2.9; c2 = (w * .61 + len(who) * .83) % 3.1
        if c1 > 2.78 and k + "+blink" in r.faces: k += "+blink"  # blinks run on the film clock, not the shot's (or everyone would blink at the same moment of every shot)
        elif c2 > 2.74 and k + "+l" in r.faces: q_ = k + ("+l" if int(w * .61 / 3.1 + len(who)) % 2 else "+r"); k = q_ if q_ in r.faces else k  # a glance aside (0.6 s), for the faces that have one
    r.face(k); return r
def wk(who, x, y, rot, t, s=0, face="smile", rate=1.7, amp=24, arms=18, z=0, scale=None, wear=(), **k): return act(who, x, y, rot, t, walk(t + s, rate, amp, arms, 2, **k), face, z=z, scale=scale, live=False, wear=wear)
def rn(who, x, y, rot, t, s=0, face="shout", rate=2.8, z=0, scale=None, wear=(), dust=True, **k):
    r = act(who, x, y, rot, t, run(t + s, rate, **k), face, z=z, scale=scale, live=False, wear=wear); v = X["vel"].get(who)
    if dust and v and not X.get("pre") and math.hypot(v[0], v[1]) > 1.5: age = (((t + s) * rate) % 1.0) / rate; puff((x - v[0] * age, y - v[1] * age, z + .1), age, .75 * (scale or SCALE.get(who, 1)))  # a dust puff where each foot landed
    return r
CUTS = []
CALM = float(os.environ.get("CALM", ".35"))  # THE CAMERA DIAL (owner, Dec 25: "the camera moves way too much"): 1 = the old busy camera, 0 = nearly locked off. It scales swings, run-ups, shakes and zooms; whips are off below 1
def pacecut(name, at, first=False, **alt):  # the extra angles of the pace pass: only with the old busy camera
    if CALM >= 1: subshot(name, at, first, **alt)
def subshot(name, at, first=False, **alt):
    """a CUT inside a shot: subshot("v19b_cat", 19.56, z=1.3) makes a new shot v19b_cat that starts at film time 19.56 (a word start) inside v19_*: the action goes on untouched, the camera jumps to a second angle.
    alt: az = orbit round the target in degrees (+ = the camera steps to its right), dh = higher (+) or lower, z = lens factor (1.3 = punch in, .8 = wider), dist = distance factor, dt = (dx, dy, dz) moves the target.
    No alt = back to the shot's own angle. first=True: the alt angle is the FIRST part and the shot's own angle comes after the cut. (the name starts with `shot(` on purpose: the assemble script finds caption shots that way)"""
    CUTS.append((name, at, first, alt))
def eyedown(dz=1.5): X["eye"].location.z -= dz; [setattr(o.location, "z", z0 - dz) for o, z0 in X["eyeparts"]]  # the machine's eye sinks behind whoever stands in front of it (in the hook it peeked over Milo's hair like a cap)
ARC = 9.0  # every camera also swings this many degrees round its subject over the shot (left in one shot, right in the next): the background slides behind the face
ARCS = dict(corr=15.0, lunch=15.0, bed=14.0, town=11.0, school=11.0); TRAVELS = dict(corr=3.3, lunch=3.3, bed=3.2)  # (the sets that measured too still get a wider swing and a longer travel)
TRAVEL = 2.6  # push() starts this many times farther from its end position than the shot asked: cameras travel, they do not only drift (a shot can pass tr=1)
def cam(t, keys, tgt=None, shake=.025, linear=False, dof=None, roll=0, fstop=None, zoom=(), hit=(), whip=None, out=None, arc=None):
    """keys: [(t, loc, target, lens)].  zoom=[(t0, amount)]: a crash zoom (the lens jumps by `amount` with an overshoot, and stays); hit=[(t0, amp)]: an impact shake that dies out;
    whip=(dx, dy, dz): the shot starts off its subject by this much and whips onto it in 0.2 s; out=(dx, dy, dz): it whips away over its last 0.12 s"""
    if CALM < 1: shake *= CALM; roll *= CALM; zoom = [(q, m * (.3 + .7 * CALM)) for q, m in zoom]; hit = [(q, m * CALM) for q, m in hit]; whip = out = None
    f = (lambda k: max(0, min(1, k))) if linear else ez; c = R["cam"]; loc = V(keyed([(k[0], k[1]) for k in keys], t, f)); tg = V(tgt) if tgt is not None else V(keyed([(k[0], k[2]) for k in keys], t, f)); ln = keyed([(k[0], k[3]) for k in keys], t, f)
    for t0, amt in zoom:
        if t >= t0: ln *= 1 + amt * back((t - t0) / .2)
    arc = (X.get("arc", ARC) if arc is None else arc) * min(1, CALM)
    if arc and keys[-1][0] > 0: d = loc - tg; az = math.radians(arc * (min(1, t / keys[-1][0]) - .5) * (1 if int((X.get("abs", 0) - t) * 7) % 2 else -1)); c_, s_ = math.cos(az), math.sin(az); loc = tg + V((d.x * c_ - d.y * s_, d.x * s_ + d.y * c_, d.z))
    A_ = X.get("alt")
    if A_: d = loc - tg; az = math.radians(A_.get("az", 0)); c_, s_ = math.cos(az), math.sin(az); loc = tg + V((d.x * c_ - d.y * s_, d.x * s_ + d.y * c_, d.z)) * A_.get("dist", 1.0) + V((0, 0, A_.get("dh", 0.0))); loc.z = max(.6, loc.z); tg = tg + V(A_.get("dt", (0, 0, 0))); ln *= A_.get("z", 1.0)
    j = lambda s: noise.noise((t * 1.4, s, 0)) * 2; loc += V((j(1), j(2), j(3))) * shake; tg += V((j(4), j(5), j(6))) * shake
    for t0, amp in hit:
        if t >= t0: e = amp * math.exp(-(t - t0) * 9); n_ = lambda s: noise.noise((t * 21, s, 3)) * 2; loc += V((n_(1), n_(2), n_(3))) * e; tg += V((n_(4), n_(5), n_(6))) * e; roll += n_(7) * e * 25
    if whip is not None and t < .22: w = (1 - back(t / .16)) * .4; tg += V(whip) * w; loc += V(whip) * w * .25  # (a short whip that starts on the set, never on empty sky or floor: the long one gave blank first frames)
    if out is not None: w = ez((t - keys[-1][0] + .12) / .12) ** 2; tg += V(out) * w; loc += V(out) * w * .25
    aim(c, loc, tg); c.rotation_euler.rotate_axis("Z", math.radians(roll + j(7) * shake * 14)); c.data.lens = ln; c.data.dof.focus_distance = dof or (tg - loc).length; X["tg"] = tg; X["loc"] = loc; X["wide"] = (tg - loc).length * 18 / ln > 4.4
    if fstop: c.data.dof.aperture_fstop = fstop
def push(t, T, a, b, tg, l0, l1=None, tg2=None, tr=None, **k): a = tuple(V(b) + (V(a) - V(b)) * (1 + ((X.get("trav", TRAVEL) if tr is None else tr) - 1) * min(1, CALM * .5))); cam(t, [(0, a, tg, l0), (T, b, tg2 or tg, l1 or l0)], **k)
def use(n): F.COL[n].hide_render = False; return X.get(n)
def at(e, loc, rot=(0, 0, 0), s=1): e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; e.scale = (s,) * 3 if not hasattr(s, "__len__") else s; return e
def hp(r, p): X.get("pre") or bpy.context.view_layer.update(); return r.head.matrix_world @ V(p)  # a point in character space on the head -> world
def bp(r, p): X.get("pre") or bpy.context.view_layer.update(); return r.body.matrix_world @ V(p)  # a point in body space (shoulders at z 1.8) -> world
_hand0 = cast.Rig.hand
def _hand(s, side, d=1.72): return V((0, 0, 0)) if X.get("pre") else _hand0(s, side, d)  # (a hand position costs a whole scene update: the look-back passes do not need it)
cast.Rig.hand = _hand
def hold(n, r, side="R", off=(0, 0, 0), rot=None, s=1):  # a prop in a hand: it follows the arm
    h = r.hand(side); return at(use(n), (h.x + off[0], h.y + off[1], h.z + off[2]), rot if rot is not None else (0, 0, math.degrees(r.root.rotation_euler.z)), s)
def kitty(x, y, z=0, rot=0, cape=True, s=1.0, do=(), look=0.0, t=None, tail=1.0):
    """the gray cat with the bandaid; rot 0 faces the camera (-y). He never sits still: the tail swishes, he blinks and breathes, his head turns by `look` degrees,
    and he reacts: do = [(t0, name[, amount])] with hop jump nod tilt shake look proud wiggle duck (shot time)"""
    a = X.get("abs", 0); t = X.get("t", 0) if t is None else t; C = X["cat_"]; dz = 0.0; sq = .02 * _s(a * 2.6); hy = look + 5 * _s(a * .9); hpt = 0.0; hr = 3 * _s(a * .7); yaw = 0.0; tw = tail; pf = 1.0
    for b in do:
        u = t - b[0]; n = b[1]; k = b[2] if len(b) > 2 else 1
        if u < 0: continue
        if n == "hop":
            if u < .4 * max(1, k): v = (u % .4) / .4; dz += 1.6 * v * (1 - v); sq += (.1 * (1 - v / .15) if v < .15 else -.05 * _s(math.pi * v))
        elif n == "jump":
            if u < .5: v = u / .5; dz += 4.4 * k * v * (1 - v); sq -= .08 * _s(math.pi * v); pf += .12 * _s(math.pi * v); tw = 3
            elif u < .75: sq += .16 * (1 - (u - .5) / .25)
        elif n == "nod": hpt += 14 * max(0, _s(u * 11)) * (u < .86)
        elif n == "tilt": hr += 18 * k * back(u / .2)
        elif n == "shake": hy += 22 * _s(u * 13) * (u < .73)
        elif n == "look": hy += k * back(u / .18)
        elif n == "proud": hpt -= 12 * back(u / .25); sq -= .05 * back(u / .25)
        elif n == "wiggle":
            if u < 1.2: yaw += 9 * _s(u * 12); tw = 2.5
        elif n == "duck": sq += .22 * back(u / .15) * (1 - ez((u - .5 * k) / .2))
    sc3 = (s * pf * (1 + .5 * sq), s * pf * (1 + .5 * sq), s * pf * (1 - sq)); at(use("cat"), (x, y, z + dz * s), (0, 0, rot + yaw), sc3); C["head"].rotation_euler = (math.radians(hpt), math.radians(hr), math.radians(hy)); C["tail"].rotation_euler = (math.radians(8 * _s(a * 2.3)), 0, math.radians(24 * _s(a * 3.1) * tw))
    for o in C["eyes"]: o.scale.z = .15 if (a * .9 + .3) % 3.3 > 3.19 else 1
    if cape: at(use("catcape"), (x, y, z + dz * s), (0, 0, rot + yaw), sc3)
def build_common():
    global sc; sc = F.sc; F.CUR[0] = None; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes["Background"]; tc = t.nodes.new("ShaderNodeTexCoord"); sp = t.nodes.new("ShaderNodeSeparateXYZ"); rp = t.nodes.new("ShaderNodeValToRGB"); t.links.new(tc.outputs["Generated"], sp.inputs[0]); t.links.new(sp.outputs[2], rp.inputs[0]); t.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = .0; e[1].position = .62; m = e.new(.22); MV["world"] = dict(hor=e[0], mid=e[1], top=e[2]); MV["amb"] = bg.inputs[1]
    R["sun"] = light("SUN", (0, 0, 50), 2, "#ffffff"); R["sun"].data.angle = .06; R["key"] = light("AREA", (0, 0, 5), 100, "#ffffff", 3); R["rim"] = light("AREA", (0, 0, 5), 100, "#ffffff", 3)
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); sc.camera = o; c.clip_start = float(os.environ.get("CLIP", .05)); c.clip_end = 1500; c.dof.use_dof = True; c.dof.aperture_fstop = 1.4; R["cam"] = o
DEFAULT_FACES = ("neutral", "neutral+blink", "smile", "smile+blink", "happy", "worried", "scared", "grin", "sad", "shout", "awe", "sly", "determined")
def film(shots_file, END, out="out/villain"):
    """the whole pipeline for one episode: python villainN.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--chunk k/n] [--times 0.2,0.8] [--list]
    --part deals frames out in blocks of 30 (every process builds the whole film: about 6 GB each); --chunk cuts the film into n pieces in order (each process builds only what its piece needs)"""
    global A; ap = argparse.ArgumentParser(); [ap.add_argument("--" + k, default=d) for k, d in (("out", out), ("shots", ""), ("part", "0/1"), ("times", ""))]; ap.add_argument("--fps", type=int, default=60); ap.add_argument("--scale", type=float, default=1); ap.add_argument("--samples", type=int, default=24); ap.add_argument("--list", action="store_true"); ap.add_argument("--chunk", default=""); ap.add_argument("--dry", action="store_true"); A = ap.parse_args()
    G = globals(); G["END"] = END; exec(compile(open(shots_file).read(), shots_file, "exec"), G); SHOTS.sort(key=lambda s: s["t0"])
    base = list(SHOTS)
    for i, s in enumerate(base): s["T"] = (base[i + 1]["t0"] if i + 1 < len(base) else END) - s["t0"]; s["src"] = s["f"]; s["dt"] = 0.0; s["alt"] = None  # (a shot always gets its whole length and its own clock, cut or not)
    for name, at, first, alt in CUTS:
        hd = name.split("_")[0].rstrip("bcde"); s = next(x for x in base if x["name"].split("_")[0] == hd); dt = round(at - s["t0"], 4); assert .3 < dt < s["T"] - .3, (name, at)
        SHOTS.append(dict(name=name, t0=at, set=s["set"], mood=s["mood"], src=s["src"], T=s["T"], dt=dt, alt=None if first else (alt or None)))
        if first: s["alt"] = alt
    for s in SHOTS: s["f"] = (lambda t, T, f0=s["src"], a=s["alt"]: (X.__setitem__("alt", a), f0(t, T)))
    SHOTS.sort(key=lambda s: s["t0"])
    for i, s in enumerate(SHOTS): s["t1"] = SHOTS[i + 1]["t0"] if i + 1 < len(SHOTS) else END
    if A.list: [print(f'{s["t0"]:7.2f} {s["t1"] - s["t0"]:5.2f} {s["name"]:16s} {s["set"]} {s["mood"]}') for s in SHOTS]; print(f"{len(SHOTS)} shots, END {END}, {round(END * A.fps)} frames at {A.fps} fps; longest {max(s['t1'] - s['t0'] for s in SHOTS):.2f} s, shortest {min(s['t1'] - s['t0'] for s in SHOTS):.2f} s"); sys.exit()
    tm = G.get("TMAP")  # (a voice with other timing: [[film second, story second], ...]; the frames are then numbered on the film's clock and every shot plays on the story clock)
    if tm:
        import numpy as np
        N_, O_ = zip(*tm); film2story = lambda q: float(np.interp(q, N_, O_)); story2film = lambda q: float(np.interp(q, O_, N_))
    else: film2story = story2film = float
    want = [s for s in SHOTS if not A.shots or s["name"] in A.shots.split(",")]; jobs = []
    for s in want:
        f0, f1 = round(story2film(s["t0"]) * A.fps), round(story2film(s["t1"]) * A.fps)
        for f in range(f0, f1) if not A.times else [min(f1 - 1, round(story2film(s["t0"] + float(x) * (s["t1"] - s["t0"])) * A.fps)) for x in A.times.split(",")]: jobs.append((s, f))
    k, n = map(int, A.part.split("/")); jobs = [j for i, j in enumerate(jobs) if (i // 30) % n == k] if not A.times else jobs[k::n]
    if A.chunk: k, n = map(int, A.chunk.split("/")); jobs = jobs[len(jobs) * k // n:len(jobs) * (k + 1) // n]
    os.makedirs(A.out, exist_ok=True); path = lambda f: os.path.join(os.path.abspath(A.out), f"f_{f:05d}.jpg"); jobs = [j for j in jobs if not os.path.exists(path(j[1]))]
    if not jobs: print("nothing to do"); sys.exit()
    T0 = time.time(); F.init(); build_common(); inks(); X["badges"] = []
    for n_ in sorted({j[0]["set"] for j in jobs}): SETS[n_]()
    if "winsky" in X: X["winmat"] = X["winsky"].data.materials[0]
    build_props(); build_fx(); X["ranks"] = [Rank(i) for i in range(6)]; R["hose"] = F.String("hose", .07, 48, "#3f8a3c", 0); R["jet"] = F.String("jet", .1, 32, "#9fdcff", .7); R["leash"] = F.String("leash", .03, 24, "#d8362e", 0); F.CUR[0] = None; PROPS = [n_ for n_ in F.COL if n_ not in SETS and n_ not in ("hose", "jet", "leash", "ranks", "fx")]
    HELP = G.get("HELP", {}); FACES = G.get("FACES", {})
    def flat(c): return [y for x in c for y in (flat(x) if isinstance(x, (tuple, frozenset)) else [x])]
    def who(c): return {x for x in flat(c.co_consts) if isinstance(x, str) and x in cast.CAST} | {w for n_ in c.co_names for w in HELP.get(n_, ())} | {w for q in c.co_consts if hasattr(q, "co_consts") for w in who(q)}
    whof = lambda f: who(f.__code__).union(*(whof(q) for q in f.__defaults__ or () if hasattr(q, "__code__")))  # (a shot borrowed from another film carries it as a default argument)
    NEED = set().union(*(whof(s["src"]) for s in {id(j[0]): j[0] for j in jobs}.values()))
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
    def reset(s, a):
        X["arc"] = ARCS.get(s["set"], ARC); X["trav"] = TRAVELS.get(s["set"], TRAVEL); X["key"] = X["rimk"] = 1; X["side"] = -1; X["abs"] = a; X["badges"] = []; X["mood2"] = None; X["fxq"] = []; X["fxn"] = {}; X["wide"] = False; X["wind"] = 0; X["alt"] = None  # (a shot may set X["wind"], degrees, to blow a cape back)
        if X.get("pre"): return  # (the look-back passes pose nothing, so there is nothing to put back)
        for n_, c in F.COL.items(): c.hide_render = n_ in PROPS or n_ == "fx" or (n_ in SETS and n_ != s["set"])
        for q in RIGS:
            q.show(False)
            if hasattr(q, "_pale"): pale(q, False)
        for n_ in ("hose", "jet", "leash"): R[n_].o.hide_render = True
        for o in X["fxall"]: o.location = (0, 0, -80)
        screen(); R["cam"].data.dof.aperture_fstop = 1.4
        if "scan" in X: X["scan"].location.z = -9
        if "jaildoor" in X: X["jaildoor"].rotation_euler = (0, 0, 0)
        if "water" in X: X["water"].location.z = -6
        if "blanket" in X: X["blanket"].hide_render = False
        if "eye" in X: X["eye"].location = (0, 8.2, 5.75); [setattr(o.location, "z", z0) for o, z0 in X["eyeparts"]]
        for o in X.get("rday", ()): o.location.z = 20.6
        if "poster" in X: X["poster"].location.z = 8.6
        if "dogtail" in X: X["dogtail"].rotation_euler = (0, 0, 0)
        if "mover" in X: X["mover"].location = (TX + 2.4, -300, 0)
        for n_ in ("icecart", "fountain"):
            if n_ in X: X[n_].location.z = 0
        world(s["set"], a)
        if EACH: EACH(a)
    for s, f in jobs:
        a = film2story(f / A.fps); t = max(0, a - s["t0"]) + s["dt"]; T = s["T"]; X["hist"] = {1: {}, 2: {}}; X["vel"] = {}; d = {}
        for pre, dt in ((2, .16), (1, .08)):  # where was everybody a moment ago? (a shot is a pure function of its time, so ask it; before the shot's start it is extrapolated, or held if it cannot be)
            for tp in (t - dt, max(0.0, t - dt)):
                X["pre"] = pre; X["hist"][pre] = {}; reset(s, a - (t - tp)); X["t"] = tp; d[pre] = t - tp
                try: s["f"](tp, T); break
                except Exception: X["hist"][pre] = {}; d[pre] = 0.0
        X["hdt"] = (d[1], d[2]); X["pre"] = 0; reset(s, a); X["t"] = t
        s["f"](t, T); m2 = X["mood2"] or (s["mood"], 0); mood(s["mood"], *m2); rig(X["key"], X["rimk"], X["side"]); _badges(); _fx(s["set"])
        if A.dry: print(f"dry {s['name']} {f}", flush=True); continue
        sc.render.filepath = path(f); a = time.time(); bpy.ops.render.render(write_still=True); print(f"{s['name']} {f} {time.time() - a:.2f}", flush=True)
