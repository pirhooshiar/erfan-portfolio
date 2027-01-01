"""In this town, when you get embarrassed, you disappear. Same kids, look and light as the sandwich story (sold_world / sold_real / real_sets). New here: Sophia, Mr. Finch, the grown-ups, classmates, the cafeteria, the school stage, a classroom, the bus, and the disappearing itself."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector as V
import villain_world as VW; _props = VW.build_props; _dress0 = None
import sold_world as SW, sold_space as SP, sold_real as SR, real_sets as RS, toon_look as TL, film as F, cast, hair_mop, hair_ugc
from film import box, cyl, blob, mesh, light, text
from sold_space import KX, E, picture, ring, lathe, tube, FT, rad, C, SN, PI
X = VW.X; T = SR.T; GX, GS, GL = 3000, 3200, 3400
sol = lambda n, c, r=.5, **k: RS.solid("g_" + n, c, r, **k)
# ---------------------------------------------------------------- who is who
P_ = SW.P_; jk = dict(kind="jacket"); SSK, FSK = "#f0cbb0", "#e6bd9f"
cast.CAST.update(
 sophia=P_(SSK, **jk, cloth="#3f9aa8", tee="#f4efe6", trim="#f4efe6", ink="#e2506a", icon="star", legs="#3a4f7c", shoe="#f2efe8", bands=((.60, .66, "#f4efe6"),)),
 gfinch=P_(FSK, **jk, cloth="#3b5a86", tee="#e8dcc0", trim="#d8a83a", ink="#b8442e", icon="stripes", legs="#f4efe4", shoe="#2c2420", bands=((.58, .62, "#d8a83a"), (.65, .69, "#d8a83a"))),
 gprin=P_("#8a5c42", **jk, cloth="#2a2f45", tee="#e9e6de", trim="#8a2a34", ink="#8a2a34", legs="#23273a", shoe="#1c1614"),
 gmail=P_("#d8a888", **jk, cloth="#4a78b0", tee="#dfe6ee", trim="#c83a30", ink="#c83a30", legs="#2e3c5a", shoe="#241c18", bands=((.60, .66, "#c83a30"),)),
 glady=P_("#eac4a8", kind="hoodie", cloth="#f0ece2", word="SOUP", num="", trim="#7a2a22", ink="#d8452e", wsize=250, legs="#6a7890", shoe="#e9e6de"),
 gk1=P_("#6f4630", kind="hoodie", cloth="#c8502e", word="ZOOM", num="5", trim="#5a1a10", ink="#ffe9c8", wsize=250, legs="#2c3448", shoe="#f0ece4"),
 gk2=P_("#f0cdb4", **jk, cloth="#2f6b4a", tee="#e8e2d2", trim="#e0a030", ink="#e0a030", icon="star", legs="#4a4038", shoe="#b8442e"),
 gk3=P_("#eec8ac", kind="hoodie", cloth="#7a4a9a", word="WOW", num="3", trim="#30184a", ink="#f4e6ff", wsize=330, legs="#3a3f54", shoe="#e4e0ea"),
 gk4=P_("#e4bc98", **jk, cloth="#b0392e", tee="#2c3040", trim="#f0e6d2", ink="#f0e6d2", icon="stripes", legs="#28303e", shoe="#f0ece4"),
 gk5=P_("#a5714e", **jk, cloth="#d08a2c", tee="#f0ece2", trim="#3a3026", ink="#2f6fa0", icon="star", legs="#30445e", shoe="#40352c"))
VW.SCALE.update(gfinch=1.08, gprin=1.12, gmail=1.07, glady=1.05, sophia=.98, gk1=.97, gk2=1.0, gk3=.96, gk4=.98, gk5=1.0)
SW.HAIR.update(sophia=(("#1c0d08", "#5a2f1c", "#a8683c"), "crop"), gfinch=(("#4a423c", "#8a8078", "#c8bfb4"), "crop"), gprin=(("#121012", "#2c282c", "#5a5458"), "crop"), gmail=(("#2a140a", "#6a3a1c", "#a86a38"), "crop"), glady=(("#3a2a24", "#7a5a48", "#b08a70"), "crop"),
 gk1=(("#050506", "#17141a", "#3a343c"), "spikes"), gk2=(("#4a1a0a", "#a84a1c", "#e08a48"), "shag"), gk3=(("#4a3014", "#a87a3c", "#e0ba78"), "crop"), gk4=(("#060608", "#1a1a22", "#44444f"), "shag"), gk5=(("#140a06", "#3a2014", "#70442a"), "crop"))
_bf = cast.block_face
def girlface(kind):  # the same inked faces with lashes and warm cheeks
    f = cast.tex("gsoph_" + kind.replace("+", "_") + cast.LOOK["skin"][1:])
    if os.path.exists(f): return f
    im = Image.open(_bf(kind)).convert("RGB") if isinstance(_bf(kind), str) else _bf(kind); N = im.size[0]; qx, qy = .63, .78; P = lambda x, y: (N * ((x - .5) / qx + .5), N * ((y - .11) / qy)); b = Image.new("L", (N, N), 0); e = ImageDraw.Draw(b)
    for m in (-1, 1): x, y = P(.5 + m * .185, .565); e.ellipse((x - .075 * N, y - .042 * N, x + .075 * N, y + .042 * N), fill=105)
    im.paste(Image.new("RGB", (N, N), (226, 104, 104)), None, b.filter(ImageFilter.GaussianBlur(N * .022))); d = ImageDraw.Draw(im)
    if "blink" not in kind:
        for m in (-1, 1):
            for (x0, y0), (x1, y1) in (((.176, .352), (.222, .318)), ((.190, .378), (.238, .356))): d.line([P(.5 + m * x0, y0), P(.5 + m * (x0 + x1) / 2, (y0 + y1) / 2 + .006), P(.5 + m * x1, y1)], fill=(16, 10, 12), width=int(N * .016), joint="curve")
    im.save(f); return f
cast.block_face = lambda kind="smile": girlface(kind) if cast.LOOK.get("girl") or cast.LOOK.get("skin") == SSK else _bf(kind)
def boxers(im, part, side):  # long cartoon shorts with hearts, bare knees, one striped sock
    if part != "leg": return im
    W, H = im.size; d = ImageDraw.Draw(im); R_ = lambda y0, y1, c: d.rectangle((0, y0 * H, W, y1 * H), fill=c); sk = tuple(int(v * .97) for v in cast.rgb(FSK)[:3]); R_(0, .60, (246, 240, 228)); R_(.555, .60, (206, 52, 52)); R_(.60, .74, sk); R_(.74, 1, (236, 232, 224)); [R_(y, y + .022, (206, 52, 52)) for y in (.76, .80)]
    for j in range(3):
        for i in range(3):
            x, y, s = W * (.17 + .33 * i + (.16 if j % 2 else 0)), H * (.10 + .17 * j), W * .062
            if x < W * .95: d.ellipse((x - 1.05 * s, y - s, x + .05 * s, y + .1 * s), fill=(214, 40, 56)); d.ellipse((x - .05 * s, y - s, x + 1.05 * s, y + .1 * s), fill=(214, 40, 56)); d.polygon([(x - s, y - .3 * s), (x + s, y - .3 * s), (x, y + 1.15 * s)], fill=(214, 40, 56))
    return im
_d1 = VW.dress; VANISH = ("franklin", "sophia", "peterson", "gfinch", "gmail", "glady", "gk2", "mikey")
import sold_new  # Mr. Peterson, glass, and the picture helpers (its own props stay out of this film)
VW.build_props = _props
def dress(r):
    w = r.who; _dz(r); F.CUR[0] = "grig"; before = set(bpy.data.objects); cm = lambda n, c, **k: cast.mat(w + n, c, **k); HP, NK, B = (0, 0, 4.97), (0, 0, 4.02), (0, 0, 2); S = VW._sphere
    if w == "sophia": hair_ugc.apply(r, "layers", None, SW.HAIR[w][0]); m = cm("clip", "#e2506a", rough=.35); [cast.hang(S((-.86 + .05 * k, -.44 + .0 * k, 5.12 - .12 * k), (.05, .10, .10), m, 14), r.hairp, HP) for k in range(2)]
    if w == "gk3": hair_ugc.apply(r, "layers", None, SW.HAIR[w][0])
    if w in ("gk2", "gk4"): hair_mop.mop(r, SW.HAIR[w][0], tight=.45 if w == "gk2" else .25)
    if w == "gfinch": VW.repaint(r, boxers, "box"); m = cm("mo", "#b8aea4", rough=.9); [cast.hang(blob2((q * .17, -.66, 4.50), (.20, .07, .085), m, rot=q * 16), r.neck, NK) for q in (-1, 1)]; cap = cm("badge", "#d8a83a", rough=.3, metal=.6); cast.hang(cast.limbbox((-.62, -.56, 3.45), (.34, .05, .24), cap, .03), r.body, B)
    if w == "glady": n = cm("net", "#8a6a58", rough=.9); cast.hang(S((0, .30, 5.62), (.46, .42, .36), n, 24), r.hairp, HP)
    if w in ("gprin",):
        g = cm("gl", "#16141a", rough=.3)
        for m in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.21, minor_radius=.026, major_segments=32, minor_segments=8, location=(m * .235, -.665, 4.74), rotation=(PI / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(g); cast.hang(o, r.neck, NK)
        tie = cm("tie", "#a8323c", rough=.6); cast.hang(cast.limbbox((0, -.53, 3.30), (.26, .05, 1.05), tie, .03), r.body, B); cast.hang(cast.limbbox((0, -.54, 3.84), (.30, .06, .18), tie, .03), r.body, B)
    if w == "gmail": bg = cm("bag", "#8a5a32", rough=.8); cast.hang(cast.limbbox((1.0, -.62, 2.25), (.95, .34, .85), bg, .08), r.body, B); cast.hang(cast.limbbox((1.0, -.80, 2.50), (.97, .06, .42), cm("bag2", "#744825", rough=.8), .03), r.body, B); o = cast.limbbox((.05, -.545, 3.12), (.17, .05, 2.5), bg, .02); o.rotation_euler = (0, rad(-38), 0); cast.hang(o, r.body, B)
    if w == "franklin":  # the tree from the school play: cardboard bark, a crown of leaves behind the face, two apples
        bk, lf, l2, ap = cm("bark", "#7a5030", rough=.9), cm("leafa", "#4f8a34", rough=.85), cm("leafb", "#6aa53e", rough=.85), cm("app", "#c8322a", rough=.35); o_ = []
        t_ = F.cyl((0, 0, 1.55), (0, 0, 3.72), 1.34, 1.18, bk, 28); t_.scale = (1, .74, 1); o_.append(cast.hang(t_, r.body, B)); [o_.append(cast.hang(cast.limbbox((x, -.98 + .02 * abs(x) * 6, z), (.07, .05, h), cm("bk2", "#5a3820", rough=.9), .02), r.body, B)) for x, z, h in ((-.5, 2.6, 1.3), (.1, 2.2, .9), (.55, 2.9, 1.1), (-.1, 3.2, .6))]
        for i in range(13):
            a = rad(-118 + 236 * i / 12); o_.append(cast.hang(blob2((1.22 * SN(a), .30, 4.72 + 1.02 * C(a)), (.50, .36, .50), lf if i % 2 else l2, amp=.22, seed=i), r.neck, NK))
        [o_.append(cast.hang(blob2((x, .62, z), (.85, .40, .75), lf, amp=.2, seed=9 + i), r.neck, NK)) for i, (x, z) in enumerate(((-.6, 5.3), (.6, 5.3), (0, 5.7), (-.8, 4.6), (.8, 4.6)))]; [o_.append(cast.hang(S((x, -.10, z), .17, ap, 16), r.neck, NK)) for x, z in ((-1.18, 5.30), (1.02, 5.62))]; r.opt["tree"] = o_
    r.objs += [o for o in bpy.data.objects if o not in before and o not in r.objs]
    F.CUR[0] = None
    if w in VANISH: vanish_ready(r)
_dz = VW.dress; VW.dress = dress
def blob2(c, r, m, rot=0, amp=.08, seed=1): o = blob(c, r, m, seed, None, amp, 3); o.rotation_euler = (0, rad(rot), 0); return o
# ---------------------------------------------------------------- disappearing: one cut through the whole kid (clothes, hair, costume), a glowing crumbly edge; a second cut eats the arms from the hands; ghost = nobody can see them but us
VG = {}
def group(name):
    g = bpy.data.node_groups.new(name, "ShaderNodeTree"); I = g.interface; I.new_socket("In", in_out="INPUT", socket_type="NodeSocketShader"); I.new_socket("Out", in_out="OUTPUT", socket_type="NodeSocketShader"); N, L = g.nodes.new, g.links.new; i, o = N("NodeGroupInput"), N("NodeGroupOutput"); ge = N("ShaderNodeNewGeometry")
    def val(n, v=0.0): q = N("ShaderNodeValue"); q.name = n; q.outputs[0].default_value = v; return q.outputs[0]
    def vec(n): q = N("ShaderNodeCombineXYZ"); q.name = n; return q.outputs[0]
    def m(op, a, b=None, c=None):
        q = N("ShaderNodeMath"); q.operation = op
        for k, v in enumerate((a, b, c)):
            if v is not None: (L(v, q.inputs[k]) if hasattr(v, "links") else setattr(q.inputs[k], "default_value", v))
        return q.outputs[0]
    def vm(op, a, b, out=1): q = N("ShaderNodeVectorMath"); q.operation = op; L(a, q.inputs[0]); L(b, q.inputs[1]); return q.outputs[out]
    P = ge.outputs["Position"]; s = m("SUBTRACT", vm("DOT_PRODUCT", P, vec("n")), val("d", 1e5))
    for k in "LR": s = m("MAXIMUM", s, m("SUBTRACT", val("r" + k, -1e5), vm("DISTANCE", P, vec("h" + k))))
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.2; nz.inputs["Detail"].default_value = 3; L(P, nz.inputs["Vector"]); s = m("ADD", s, m("MULTIPLY", m("SUBTRACT", nz.outputs[0], .5), .55)); gone = m("GREATER_THAN", s, 0.0); edge = m("GREATER_THAN", s, -.085)
    em = N("ShaderNodeEmission"); em.inputs[0].default_value = (.45, .93, 1, 1); em.inputs[1].default_value = 2.6; tr = N("ShaderNodeBsdfTransparent"); a = N("ShaderNodeMixShader"); L(edge, a.inputs[0]); L(i.outputs[0], a.inputs[1]); L(em.outputs[0], a.inputs[2])
    lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; e2 = N("ShaderNodeEmission"); e2.inputs[0].default_value = (.50, .86, 1, 1); e2.inputs[1].default_value = 1.15; gm = N("ShaderNodeMixShader"); tr2 = N("ShaderNodeBsdfTransparent"); L(m("ADD", m("MULTIPLY", lw.outputs["Facing"], .85), .05), gm.inputs[0]); L(tr2.outputs[0], gm.inputs[1]); L(e2.outputs[0], gm.inputs[2])
    half = N("ShaderNodeMixShader"); half.inputs[0].default_value = .46; L(gm.outputs[0], half.inputs[1]); L(i.outputs[0], half.inputs[2]); gh = N("ShaderNodeMixShader"); L(val("ghost"), gh.inputs[0]); L(a.outputs[0], gh.inputs[1]); L(half.outputs[0], gh.inputs[2])
    z = N("ShaderNodeMixShader"); L(gone, z.inputs[0]); L(gh.outputs[0], z.inputs[1]); L(tr.outputs[0], z.inputs[2]); L(z.outputs[0], o.inputs[0]); return g
def vanish_ready(r):
    A, B = group("GA_" + r.who), group("GB_" + r.who); VG[r.who] = (A, B); arms = set()
    for o in r.objs:
        p = o.parent
        while p and p not in (r.aL, r.aR): p = p.parent
        if p: arms.add(o.name)
    done = {}
    for o in r.objs:
        for sl in getattr(o, "material_slots", ()):
            m = sl.material
            if not m: continue
            k = (m.name, o.name in arms)
            if k not in done:
                if m.get("gv") and m.get("gv") != (2 if k[1] else 1): m = m.copy(); m["gv"] = 0
                done[k] = m
                if not m.get("gv"): hook(m, B if k[1] else A, not k[1] and "hair" not in m.name.lower()); m["gv"] = 2 if k[1] else 1
            sl.material = done[k]
    for m in r.faces.values():
        if not m.get("gv"): hook(m, A, True); m["gv"] = 1
def hook(m, g, cull):
    t = m.node_tree; o = next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL"); l = o.inputs[0].links[0]; src = l.from_socket; q = t.nodes.new("ShaderNodeGroup"); q.node_tree = g; t.links.new(src, q.inputs[0]); t.links.new(q.outputs[0], o.inputs[0]); m.use_backface_culling = cull
def cut(who, n=None, d=1e5, hands=None, ghost=0.0):
    """n, d: gone where dot(p, n) > d.  hands: (point, radius) for left and right, eaten from there"""
    for i, g in enumerate(VG[who]):
        v = g.nodes; n_ = n or (0, 0, 1); [setattr(v["n"].inputs[k], "default_value", n_[k]) for k in range(3)]; v["d"].outputs[0].default_value = d; v["ghost"].outputs[0].default_value = ghost
        for s, k in zip("LR", (0, 1)):
            h = hands[k] if hands and i else ((0, 0, 0), -1e5); [setattr(v["h" + s].inputs[q], "default_value", h[0][q]) for q in range(3)]; v["r" + s].outputs[0].default_value = h[1]
def whole(): [cut(w) for w in VG]
def van(who, k, mode="up", ghost=0.0):
    """k 0..1 of the way gone. up: from the shoes up.  side: a slanted cut that leaves the face (k .5 = half a kid).  hands / arms: eaten from the fingertips.  back: k 0..1 of the way BACK, shoes first"""
    if X.get("pre") or who not in VG: return
    r = VW.R[who]; s = r.root.scale.x; o = r.root.location; z0 = o.z
    if mode == "up": k >= 1 and r.show(False); cut(who, (0, 0, -1), -(z0 - .45 + 7.2 * s * k), ghost=ghost)
    elif mode == "back": k <= 0 and r.show(False); cut(who, (0, 0, 1), z0 - .4 + 7.2 * s * k, ghost=ghost)
    elif mode == "side": a = r.root.rotation_euler.z; n = V((C(a) * .80, SN(a) * .80, -.60)).normalized(); c = V((o.x, o.y, z0 + 3.0 * s)); cut(who, tuple(n), n.dot(c) + (1 - 2 * k) * 3.6 * s, ghost=ghost)
    elif mode in ("hands", "arms"): cut(who, hands=[(tuple(r.hand(q, 1.95)), (-.3 + 1.15 * k if mode == "hands" else .8 + 2.1 * k) * s) for q in "LR"], ghost=ghost)
    elif mode == "ghost":
        cut(who, ghost=k)
        if who == "franklin" and not r.opt["tree"][0].hide_render:  # inside the cardboard tree the hoodie (and its word) does not show through
            for o in r.objs:
                if o.name.startswith(("torso", "limb_torso")) or (o.parent is r.body and o.type == "MESH" and o.dimensions.x > 1.9 and o not in r.opt["tree"]): o.hide_render = True
# ---------------------------------------------------------------- surfaces of the new rooms
def terrazzo(n=2048, a="#d9d0bd", b="#7fa09a"):
    im = Image.new("RGB", (n, n), a); d = ImageDraw.Draw(im); h = n // 4; [d.rectangle((i * h, j * h, i * h + h, j * h + h), fill=b) for i in range(4) for j in range(4) if (i + j) % 2]; r = random.Random(6)
    for _ in range(16000): x, y, q = r.random() * n, r.random() * n, r.uniform(1, 5); d.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill=r.choice(((120, 104, 86), (236, 230, 216), (168, 120, 92), (88, 110, 108))))
    bm = Image.new("L", (n, n), 230); e = ImageDraw.Draw(bm)
    for k in range(5): [(q.line((k * h, 0, k * h, n), fill=c, width=6), q.line((0, k * h, n, k * h), fill=c, width=6)) for q, c in ((d, (112, 100, 84)), (e, 50))]
    return RS.save("gterr", np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32) * (.84 + .24 * RS.noise_(n, 5, 9))[..., None]), RS.save("gterr_b", np.asarray(bm, np.float32) - 50 * RS.noise_(n, 8, 12) ** 2)
def boards(n, dark, lite, size, rough=(.25, .5), across=False, k=6, seed=5): a, b = RS.wood(n, dark, lite, planks=k, seed=seed, across=across); return RS.mat("g_" + n, a, size, b, rough, .25)
def cloth(n, c, size=3): w = RS.noise_(1024, (200, 3), 4, 2); return RS.mat("g_" + n, RS.save("g_" + n, RS.hx(c) * (.74 + .42 * w)[..., None]), size, None, (.85, .85), spec=.15)
def chair(P, loc, c, rot=0):
    D = E("gch%d" % len(bpy.data.objects), loc, P); D.rotation_euler = (0, 0, rad(rot)); st = T("steel"); m = sol("pl" + c[1:], c, .38)
    box((0, 0, 1.36), (1.7, 1.45, .16), m, bevel=.07, parent=D); o = box((0, .78, 2.55), (1.66, .14, 1.15), m, bevel=.07, parent=D); o.rotation_euler = (rad(-7), 0, 0)
    for x in (-.72, .72): tube([(x, -.6, 0), (x, -.58, 1.28), (x, .62, 1.28), (x, .84, 3.0)], .05, st, D, 10); tube([(x, .72, 0), (x, .60, 1.28)], .05, st, D, 10)
    return D
def lunch(P, x, y, z, half=False, i=0):  # a tray: sandwich (or half of one, with a bite), apple, carton
    D = E("glu%d" % len(bpy.data.objects), (x, y, z), P); cr, inn, ch, lf = sol("crust", "#a8662a", .8, size=.6), sol("bread", "#f0d49a", .9, size=.5), sol("cheese", "#ffb51c", .35), sol("leaf", "#5fa83a", .5, size=.4); box((0, 0, .05), (2.1, 1.35, .10), sol("tray%d" % i, ("#3a7a94", "#8a4a3a", "#5a6a8a")[i % 3], .4), bevel=.05, parent=D); w = .46 if half else .86
    for q in (0, .24): box((-.25 * half, -.12, .18 + q), (w, .74, .13), cr, bevel=.05, parent=D); box((-.25 * half, -.12, .18 + q), (w * .9, .66, .14), inn, bevel=.03, parent=D)
    box((-.25 * half, -.12, .30), (w * 1.04, .78, .05), ch, bevel=.02, parent=D)
    if half: [blob((.0, -.42 + .22 * k, .30), (.13, .14, .24), inn, k, D, .05, 2) for k in range(4)]
    blob((.72, .22, .30), .24, sol("apple", "#b8281e", .3, var=.2), i, D, .06, 3); box((-.78, .28, .42), (.38, .38, .66), sol("milk", "#efe9da", .6), bevel=.03, parent=D); return D
def dummy(x, y, z, rot, i, parent=None, face="happy", sit=False):  # people far back in a crowd
    r = random.Random(i * 7 + 3); sk, sh, hr = ("#e8bc98", "#8a5a3e", "#f0cdb0", "#b98058")[i % 4], ("#a8402e", "#2f5f94", "#3f7a4a", "#8a5a9a", "#c88a30", "#40485c")[i % 6], ("#1a1210", "#4a2a18", "#8a5a2c", "#2c2c34", "#9a8a78")[i % 5]; D = E("gdm%d" % len(bpy.data.objects), (x, y, z), parent); D.rotation_euler = (0, 0, rad(rot)); m = sol("d" + sh[1:], sh, .85); s = sol("d" + sk[1:], sk, .7); h = sol("d" + hr[1:], hr, .8); l = sol("dleg", "#2c3244", .85)
    box((0, 0, 3.0), (1.95, 1.0, 1.95), m, bevel=.08, parent=D); [box((q * 1.42, -.05, 3.0), (.86, .92, 1.9), m, bevel=.08, parent=D) for q in (-1, 1)]; [box((q * 1.42, -.05, 2.15), (.84, .90, .5), s, bevel=.1, parent=D) for q in (-1, 1)]
    [box((q * .5, 0 if not sit else -.9, 1.0 if not sit else 1.55), (.94, .96, 2.0) if not sit else (.94, 1.9, .9), l, bevel=.06, parent=D) for q in (-1, 1)]; box((0, 0, 4.74), (1.44, 1.28, 1.45), s, bevel=.34, parent=D); box((0, .14, 5.15), (1.60, 1.34, .92), h, bevel=.30, parent=D); [box((q * .62, .1, 4.75), (.34, 1.2, .9), h, bevel=.12, parent=D) for q in (-1, 1)]
    keep = cast.LOOK; cast.LOOK = dict(skin=sk); k = f"gdf{i % 4}{face}"
    if k not in bpy.data.materials: q = _bf(face); picture(k, Image.open(q) if isinstance(q, str) else q, 1.02, 1.02, D, (0, -.655, 4.66), .0)
    else: o = mesh([(-.51, 0, -.51), (.51, 0, -.51), (.51, 0, .51), (-.51, 0, .51)], [(0, 1, 2, 3)], bpy.data.materials[k], loc=(0, -.655, 4.66), parent=D); u = o.data.uv_layers.new(); [setattr(u.data[a], "uv", b) for a, b in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    cast.LOOK = keep; return D
# ---------------------------------------------------------------- the cafeteria
def build_caf():
    F.CUR[0] = "gcaf"; G = GX; fl, fb = terrazzo(); ta, tb = RS.tile_tex("gtl", "#4a8a94"); FL = RS.mat("g_floor", fl, 9.6, fb, (.12, .5), .25, .5); TI = RS.mat("g_tile", ta, 2.8, tb, (.12, .6), .5, .5); WA = RS.mat("g_wall", RS.plaster("gpl", "#eedfbe", "#e2d0a8"), 3.6, rough=(.8, .8), spec=.2); TR = sol("trim", "#f1e6cc", .4, var=.05); CE = sol("ceil", "#efe7d6", .8, var=.03, size=5); st, br, ink = T("steel"), T("brass"), T("ink"); wd = boards("tab", "#8a5a30", "#c89a62", 3.0, k=0)
    x0, x1, y0, y1, H = -19, 19, -24, 13, 12.5; box((G, (y0 + y1) / 2, -.1), (x1 - x0, y1 - y0, .2), FL, bevel=0); box((G, (y0 + y1) / 2, H), (x1 - x0, y1 - y0, .3), CE, bevel=0)
    box((G, y1 + .3, H / 2), (x1 - x0, .6, H), WA, bevel=0); box((G, y1 - .05, 1.9), (x1 - x0, .1, 3.8), TI, bevel=0); box((G, y1 - .12, 3.9), (x1 - x0, .26, .24), TR, bevel=.06)
    for s in (-1, 1): box((G + s * 19.3, -5.5, 1.9), (.6, 37, 3.8), TI, bevel=0); box((G + s * 18.96, -5.5, 3.9), (.26, 37, .24), TR, bevel=.06); box((G + s * 19.3, -5.5, 11.6), (.6, 37, 1.8), WA, bevel=0)
    sk = RS.glow("g_sky", "#bfe2f4", 1.25)
    for s in (-1, 1):  # tall windows down both sides
        for y in range(-22, 14, 6): box((G + s * 19.3, y + 2.6, 7.3), (.6, 1.6, 7), WA, bevel=0); box((G + s * 19.5, y - .7, 7.3), (.1, 5.0, 6.8), sk, bevel=0); [box((G + s * 19.1, y - .7, z), (.24, 5.0, .2), TR, bevel=.04) for z in (4.1, 7.2, 10.5)]; [box((G + s * 19.1, y - .7 + q, 7.3), (.24, .18, 6.6), TR, bevel=.04) for q in (-2.3, 0, 2.3)]
    light("AREA", (G - 17, -4, 9), 1500, "#fff0d8", 12, (G + 4, -4, 1)); light("AREA", (G + 17, -4, 9), 700, "#dcecff", 12, (G - 4, -4, 1)); light("AREA", (G, -2, 11.8), 1100, "#fff2de", 14, (G, -2, 0))
    for x in (-10, 0, 10):
        for y in (-12, -2, 8): cyl((G + x, y, 9.9), (G + x, y, 12.4), .04, .04, ink, 8); lathe([(.14, .9), (.22, .8), (.95, .1), (1.0, 0), (.9, .04)], sol("lampsh", "#2f6a5a", .35), 36, None, (G + x, y, 9.1)); o = SP.blob((G + x, y, 9.25), (.42, .42, .36), RS.glow("g_bulb", "#ffe6b8", 2.4), 1, None, 0, 3); o.visible_shadow = False
    # the kitchen counter, the menu, pictures
    box((G + 1, 9.6, 1.5), (22, 2.4, 3.0), T("srib"), bevel=.05); box((G + 1, 9.5, 3.08), (22.5, 2.9, .16), st, bevel=.04); [cyl((G - 10, 7.9, z), (G + 12, 7.9, z), .05, .05, st, 10) for z in (2.5,)]; [box((G - 8.4 + 3.1 * k, 9.6, 3.2), (2.5, 1.6, .2), st, bevel=.05) for k in range(7)]
    for k, c in enumerate(("#a8522a", "#c8a03a", "#5f8a3a", "#a83226", "#e8dcc0", "#8a5a34", "#c8702a")): [blob((G - 8.4 + 3.1 * k + .55 * q, 9.6 + .3 * (q % 2), 3.36), (.42, .42, .26), sol("fd" + c[1:], c, .6, var=.2), 3 * k + q, None, .22, 2) for q in (-1, 0, 1)]
    box((G + 1, 9.7, 5.7), (22, 1.9, .12), st, bevel=.03); [box((G - 9.6 + 5.3 * k, 9.7, 4.4), (.12, .12, 2.5), st, bevel=0) for k in range(5)]; VW.sign("LUNCH", (G + 1, 12.5, 9.8), 1.5, 0, (8.4, 2.3), "#a8352a", "#f6ead2")
    M_ = E("gmenu", (G - 11.8, 12.7, 8.2)); im = Image.new("RGB", (900, 720), (36, 48, 42)); d = ImageDraw.Draw(im); [d.text((450, y), s, font=FT(z), anchor="mm", fill=c) for s, y, z, c in (("TODAY", 110, 100, (240, 232, 212)), ("MEATBALLS", 290, 120, (255, 196, 92)), ("tomorrow:", 450, 70, (200, 206, 196)), ("MEATBALLS", 590, 96, (226, 218, 200)))]; picture("gmenu1", im, 5.6, 4.4, M_, (0, -.12, 0), .12); box((0, .05, 0), (6.0, .2, 4.8), wd, bevel=.05, parent=M_)
    for x, k in ((9.6, 3), (14.0, 8)): box((G + x, 12.86, 8.3), (3.1, .14, 2.3), wd, bevel=.05)
    # the other tables
    for j, (x, y) in enumerate(((-11, 2.4), (11, 2.4), (-13, -7), (13, -7))):
        P = E(f"gtb{j}", (G + x, y, 0)); table(P, wd); [chair(P, (q, 1.9, 0), ("#b8442e", "#2f6a8a", "#c88a30")[(j + i) % 3]) for i, q in enumerate((-2.6, 0, 2.6))]; [lunch(P, q, -.1, 2.96, i=i + j) for i, q in enumerate((-2.6, 0, 2.6))]
    P = E("gtab", (G, -7, 0)); table(P, wd); X["gcA"] = chair(P, (-2.0, 1.9, 0), "#2f6a8a"); X["gcB"] = chair(P, (2.0, 1.9, 0), "#c8452e"); X["glA"] = lunch(P, -2.0, -.1, 2.96, i=0); X["glB"] = lunch(P, 2.0, -.1, 2.96, half=True, i=1)
    L = E("gbox", (3.55, .15, 3.28), P); m = sol("lbox", "#3f9aa8", .4); box((0, 0, 0), (.95, .5, .66), m, bevel=.12, parent=L); tube([(-.22, 0, .32), (-.2, 0, .5), (.2, 0, .5), (.22, 0, .32)], .04, T("cream"), L, 10); q = sol("hrt", "#e2506a", .4); [blob((s * .09, -.26, .05), (.12, .03, .12), q, 1, L, 0, 2) for s in (-1, 1)]; mesh([(-.2, -.285, .03), (.2, -.285, .03), (0, -.285, -.2)], [(0, 1, 2)], q, parent=L)
    F.cat(G - 15.6, 6.6, 0, 30, None); F.CUR[0] = None
def table(P, wd):
    box((0, 0, 2.84), (8.6, 2.5, .2), wd, bevel=.08, parent=P); box((0, 0, 2.72), (8.2, 2.2, .1), T("ink"), bevel=.03, parent=P); [tube([(x, -.95, 0), (x * .96, -.6, 2.7)], .07, T("steel"), P, 10) or tube([(x, .95, 0), (x * .96, .6, 2.7)], .07, T("steel"), P, 10) for x in (-3.8, 3.8)]
VW.SETS["gcaf"] = build_caf
VW.MOOD["gday"] = dict(hor="#ffe9c8", top="#ffe9c8", amb=.95, sun=("#ffe6c0", .0, (.2, .5, -.8)), fog=("#f2dcb0", 60, 260, .2), key=("#fff2e0", 2.3), rim=("#ffe2b8", 2.4)); VW.SETMOOD["gcaf"] = VW.SETMOOD["gclass"] = "gday"
# ---------------------------------------------------------------- the school stage and the seats in front of it
def curtain(x0, x1, y, z0, z1, m, n=90, amp=.34, f=3.1):
    vs = [(x0 + (x1 - x0) * i / n, y + amp * SN(i / n * (x1 - x0) * f) * (1.0 if k else 1.25), z) for k, z in enumerate((z0, z1)) for i in range(n + 1)]; o = mesh(vs, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], m, True); return o
def build_stage():
    F.CUR[0] = "gstage"; G = GS; FL = boards("stg", "#5a3418", "#a86f3c", 5.0, k=8, seed=8); RD, RD2 = cloth("vel", "#9c1c22"), cloth("vel2", "#7a141c"); gd, ink, wd = T("gold"), T("ink"), boards("prs", "#3a2012", "#6e4426", 4, k=4, seed=3); WL = sol("hallw", "#7c5a44", .8, var=.12, size=5)
    box((G, 1.5, -.2), (36, 19, .4), FL, bevel=.03); box((G, -7.9, -1.7), (36, .5, 3.2), wd, bevel=.04); box((G, -8.05, -.1), (36, .5, .3), gd, bevel=.05); [o for o in [SP.blob((G - 15 + 2.5 * k, -7.6, .12), (.24, .24, .2), RS.glow("g_foot", "#ffe2a8", 2.2), 1, None, 0, 2) for k in range(13)] if setattr(o, "visible_shadow", False)]
    curtain(G - 20, G + 20, 9.2, 0, 17, RD2); [curtain(G + s * 17 - 5, G + s * 17 + 5, 1.0, 0, 17, RD) for s in (-1, 1)]; curtain(G - 20, G + 20, -6.6, 11.6, 16.5, RD, amp=.28); box((G, -6.9, 11.55), (40, .2, .3), gd, bevel=.04)
    # the play: a painted forest on cardboard, a cardboard moon on a string
    bk = Image.new("RGB", (1400, 700), (58, 104, 150)); d = ImageDraw.Draw(bk); r = random.Random(5); [d.ellipse((x - 190, 420 + r.randint(0, 60), x + 190, 900), fill=c) for x, c in ((100, (62, 110, 70)), (480, (78, 128, 74)), (900, (60, 106, 66)), (1290, (80, 130, 78)))]; [d.ellipse((x, y, x + 9, y + 9), fill=(246, 236, 190)) for x, y in [(r.randint(0, 1390), r.randint(10, 330)) for _ in range(40)]]; picture("gback", bk.filter(ImageFilter.GaussianBlur(1)), 24, 11.5, None, (G, 8.3, 5.75), .12)
    cb, g1, g2, bn = sol("card", "#b08a58", .9), sol("cg1", "#4f8a3a", .85), sol("cg2", "#6a9f44", .85), sol("cbk", "#80552f", .85)
    for i, (x, y, s) in enumerate(((-10.5, 4.2, 1.15), (-7.2, 6.2, .95), (10.4, 4.4, 1.1), (7.0, 6.4, 1.0), (13.2, 2.5, .9), (-13.4, 2.2, .9))):
        P = E(f"gct{i}", (G + x, y, 0)); P.scale = (s,) * 3; box((0, 0, 2.0), (1.1, .14, 4.0), bn, bevel=.03, parent=P); [cyl((a, -.02 - .04 * q, z), (a, .10 - .04 * q, z), w, w, (g1, g2)[q % 2], 40, P) for q, (a, z, w) in enumerate(((0, 5.6, 2.1), (-1.3, 4.6, 1.5), (1.3, 4.7, 1.5), (.1, 6.9, 1.4)))]; box((0, .6, .5), (.9, 1.2, .12), cb, (rad(35), 0, 0), .02, P)
    mo = E("gmoon", (G + 7.5, 5.0, 11.2)); cyl((0, 0, 0), (0, .15, 0), 1.3, 1.3, sol("moon", "#f0dca0", .7), 48, mo); cyl((0, .05, 1.3), (0, .05, 6), .025, .025, ink, 6, mo)
    for x in (-9, 0, 9): light("SPOT", (G + x * 1.3, -15, 15), 5200, "#fff0d4", .6, (G + x * .5, -2, 2), spot=46)
    light("AREA", (G, -4, 11), 900, "#ffe8c6", 12, (G, -1, 0)); light("AREA", (G, -9, 9), 1500, "#ffe2c0", 12, (G, -18, 0))
    # the seats: rows that climb away from the stage
    for j in range(5):
        y, z = -12.5 - 4.2 * j, -3.3 + .8 * j; box((G, y, z - .2), (40, 4.3, .4), WL if j else FL, bevel=0)
        for i in range(-6, 7): P = E("gst%d_%d" % (j, i), (G + 2.9 * i, y, z)); P.rotation_euler = (0, 0, PI); box((0, 0, 1.25), (2.2, 1.7, .5), RD, bevel=.14, parent=P); box((0, .95, 2.4), (2.3, .4, 2.6), RD, bevel=.16, parent=P); [box((s * 1.24, .1, 1.3), (.24, 1.7, 1.7), ink, bevel=.05, parent=P) for s in (-1, 1)]
    k = 0
    for j in range(1, 5):
        for i in range(-6, 7):
            if (i * 3 + j * 5) % 7 == 0: continue
            k += 1; dummy(G + 2.9 * i, -12.5 - 4.2 * j, -3.3 + .8 * j - .1, 180, k, None, ("happy", "smile", "goofy", "awe")[k % 4], True)
    [dummy(G + 2.9 * i, -12.5, -3.4, 180, 60 + i, None, "happy", True) for i in (-6, -5, 5, 6)]
    box((G, -32, 4), (44, .5, 18), WL, bevel=0); [box((G + s * 21, -18, 5), (.5, 32, 20), WL, bevel=0) for s in (-1, 1)]; [(box((G + s * 20.6, -12 - 7 * q, 5.5), (.3, .8, 1.2), gd, bevel=.06), SP.blob((G + s * 20.2, -12 - 7 * q, 6.3), (.35, .35, .5), RS.glow("g_scn", "#ffd89a", 2.2), 1, None, 0, 2)) for s in (-1, 1) for q in range(3)]; VW.sign("EXIT", (G + 13, -31.6, 9.2), .9, 180, (4.2, 1.6), "#1f5a3a", "#e8ffe8")
    F.cat(G - 13.0, -3.6, 0, 20, None); F.CUR[0] = None
VW.SETS["gstage"] = build_stage
VW.MOOD["gshow"] = dict(hor="#4a342c", top="#4a342c", amb=.75, sun=("#ffe6c0", .0, (.2, .5, -.8)), fog=("#6a4a34", 60, 260, .1), key=("#fff0da", 2.3), rim=("#ffd9a8", 2.6)); VW.SETMOOD["gstage"] = "gshow"
# ---------------------------------------------------------------- Mr. Peterson's classroom
def build_class():
    F.CUR[0] = "gclass"; G = GL; FL = boards("cls", "#7a4e28", "#b98a54", 4.4, k=6, seed=12); WA = RS.mat("g_wall2", RS.plaster("gpl2", "#d6e0cf", "#c6d4bf"), 3.6, rough=(.8, .8), spec=.2); TR = sol("trim", "#f1e6cc", .4, var=.05); wd = boards("tab", "#8a5a30", "#c89a62", 3.0, k=0); st = T("steel")
    box((G, -6, -.1), (30, 26, .2), FL, bevel=0); box((G, 5.3, 6), (30, .6, 12.4), WA, bevel=0); box((G, 4.9, .4), (30, .2, .8), TR, bevel=.05); box((G, -6, 12), (30, 26, .3), sol("ceil", "#efe7d6", .8, var=.03, size=5), bevel=0); [box((G + s * 15, -6, 6), (.6, 26, 12.4), WA, bevel=0) for s in (-1, 1)]
    for k, s in enumerate(("MONDAY", "THURSDAY")):
        im = Image.new("RGB", (1400, 640), (42, 74, 58)); d = ImageDraw.Draw(im); r = random.Random(k); [d.ellipse((x - 130, y - 40, x + 130, y + 40), fill=(50, 84, 67)) for x, y in [(r.randint(0, 1400), r.randint(0, 640)) for _ in range(14)]]; im = im.filter(ImageFilter.GaussianBlur(18)); d = ImageDraw.Draw(im); d.text((700, 190), s, font=FT(150), anchor="mm", fill=(240, 238, 226)); d.text((430, 430), "7 x 8 = ?", font=FT(92), anchor="mm", fill=(226, 224, 206)); d.text((1040, 430), "no burping", font=FT(70), anchor="mm", fill=(244, 210, 120)) if k else d.text((1040, 430), "quiz :)", font=FT(80), anchor="mm", fill=(244, 210, 120)); X[f"gbd{k}"] = picture(f"gbd{k}", im, 13, 5.9, None, (G, 4.72, 7.0), .06)
    box((G, 4.86, 7.0), (13.7, .2, 6.6), wd, bevel=.06); box((G, 4.5, 3.9), (13.4, .5, .18), wd, bevel=.04); [box((G - 3 + k, 4.45, 4.03), (.5, .1, .1), T("cream"), bevel=.03) for k in range(3)]
    light("AREA", (G - 12, -6, 8), 1100, "#fff0d8", 10, (G, 0, 3)); light("AREA", (G, -5, 11.6), 800, "#fff4e2", 12, (G, -3, 0)); box((G + 10.4, 4.9, 7.4), (4.2, .2, 4.6), RS.glow("g_sky", "#bfe2f4", 1.25) if "g_sky" not in bpy.data.materials else bpy.data.materials["g_sky"], bevel=0); [box((G + 10.4 + x, 4.75, 7.4), (.2, .2, 4.9), TR, bevel=.04) for x in (-2.1, 0, 2.1)]; [box((G + 10.4, 4.75, z), (4.4, .2, .2), TR, bevel=.04) for z in (5.0, 7.4, 9.8)]
    P = E("gdesk", (G + 5.2, 1.6, 0)); box((0, 0, 2.5), (5, 2.2, .2), wd, bevel=.06, parent=P); box((0, .2, 1.2), (4.6, 1.7, 2.4), sol("dsk", "#7a4c28", .5), bevel=.05, parent=P); [box((-1.4, 0, 2.7 + .2 * k), (.9, 1.2, .18), sol("bk%d" % k, ("#a83226", "#2c5fa8", "#3b7a4a")[k], .7), 8 * k, .02, P) for k in range(3)]; blob((1.3, -.2, 2.85), .26, sol("apple", "#b8281e", .3, var=.2), 1, P, .06, 3)
    for j, y in enumerate((-7.5, -12.5)):
        for x in (-7.5, -2.5, 2.5, 7.5): D = E("gds", (G + x, y, 0)); box((0, .9, 2.55), (3.2, 1.8, .14), wd, bevel=.05, parent=D); [cyl((s * 1.4, .9 + q, 0), (s * 1.4, .9 + q, 2.5), .06, .06, st, 10, D) for s in (-1, 1) for q in (-.6, .6)]; chair(D, (0, -1.1, 0), "#2f6a8a", 180)
    F.cat(G - 6.2, 3.9, 0, 15, None); F.CUR[0] = None
VW.SETS["gclass"] = build_class
# ---------------------------------------------------------------- props that travel between places
def build_props():
    _props()
    def new(n): F.CUR[0] = n; return E(n, (0, 0, -80))
    st, ink, br, cream = T("steel"), T("ink"), T("brass"), T("cream"); rn = random.Random(4)
    P = new("gbus"); Y = T("bus"); box((0, 0, 4.3), (17, 4.6, 5.4), Y, bevel=.5, parent=P); box((9.4, 0, 2.9), (3.4, 4.2, 2.6), Y, bevel=.4, parent=P); gl = sol("busgl", "#31424e", .08, var=.10, spec=.8); [box((-7.0 + 2.5 * k, -2.32, 5.2), (2.0, .08, 1.8), gl, bevel=.05, parent=P) for k in range(5)]; box((6.5, -2.33, 4.1), (2.2, .08, 4.6), gl, bevel=.05, parent=P); [box((x, -2.38, 4.1), (.16, .1, 4.7), ink, bevel=.02, parent=P) for x in (5.35, 6.5, 7.65)]; [box((0, -2.33, z), (16.6, .08, .20), ink, bevel=.02, parent=P) for z in (3.55, 2.75)]; q = text("SCHOOL BUS", (-1.6, -2.36, 6.62), .74, ink, ext=.02); q.parent = P
    for x in (-5.4, 8.6): cyl((x, -2.5, 1.25), (x, -1.4, 1.25), 1.25, 1.25, T("tyre"), 40, P); cyl((x, -2.56, 1.25), (x, -2.48, 1.25), .62, .62, st, 32, P)
    box((0, -2.3, 1.75), (17, .2, .3), ink, bevel=.04, parent=P); box((8.62, 0, 5.6), (.1, 3.8, 1.9), gl, bevel=.05, parent=P); [SP.blob((11.1, s * 1.5, 3.1), (.12, .4, .4), RS.glow("g_hl", "#fff0c0", 1.4), 1, P, 0, 3) for s in (-1, 1)]; iv = [(x + rn.uniform(-.5, .5), -2.35, z, rn.uniform(.25, .5)) for x in (-8.2, -7.6, -3.2, 3.9, 8.0) for z in np.arange(1.2, 7.2, .6) if rn.random() < .8] + [(x, rn.uniform(-2, 0), 7.05, .4) for x in np.arange(-8, 8, .8)]; X["givy"] = SR.leaves("givy", iv, 9000, P, 3, .2)
    N_ = E("gnote", (2.2, -2.42, 4.2), P); im = Image.new("RGB", (700, 520), (250, 242, 220)); d = ImageDraw.Draw(im); [d.text((350, y), s, font=FT(z), anchor="mm", fill=c) for s, y, z, c in (("BACK IN", 120, 96, (40, 36, 44)), ("5 MINUTES", 250, 112, (190, 36, 30)), ("- Mr. Finch, 1987", 410, 58, (70, 64, 74)))]; picture("gnote1", im, 2.9, 2.15, N_, (0, 0, 0), .12)
    P = new("gstop"); [cyl((s * 1.25, .1, 0), (s * 1.25, .1, 5.0), .09, .09, st, 14, P) for s in (-1, 1)]; box((0, 0, 1.75), (3.3, .16, 2.3), sol("stopb", "#2c5c94", .4), bevel=.08, parent=P); box((0, -.06, 1.75), (3.06, .1, 2.06), cream, bevel=.05, parent=P)
    for s, z, c in (("BUS", 2.22, "#b8342a"), ("STOP", 1.34, "#22304a")): q = text(s, (0, -.14, z), .92, sol("st" + s, c, .5), ext=.02); q.parent = P
    P = new("gpants"); pm = sol("pants", "#3f6fb0", .85, var=.14); box((0, 0, 0), (1.9, .62, .9), pm, bevel=.12, parent=P); [box((s * .50, 0, -1.35), (.86, .56, 2.2), pm, (0, rad(s * -4), 0), .12, P) for s in (-1, 1)]; box((0, 0, .40), (1.96, .68, .24), sol("belt", "#3a2416", .5), bevel=.05, parent=P); box((0, -.35, .40), (.34, .06, .28), br, bevel=.03, parent=P)
    P = new("gcal"); im = Image.new("RGB", (1000, 760), (250, 244, 230)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1000, 170), fill=(184, 48, 40)); d.text((500, 86), "HIDING", font=FT(112), anchor="mm", fill=(255, 246, 226))
    for i in range(7):
        x, y = 125 + 250 * (i % 4) + (125 if i > 3 else 0), 315 + 270 * (i // 4); d.rounded_rectangle((x - 105, y - 110, x + 105, y + 110), 18, outline=(90, 84, 90), width=7, fill=(255, 232, 226) if i == 6 else (255, 255, 250)); d.text((x, y), str(i + 1), font=FT(120), anchor="mm", fill=(196, 36, 30) if i == 6 else (44, 42, 52))
    picture("gcal1", im, 5.2, 3.95, P, (0, 0, 0), .15); box((0, .1, 0), (5.5, .16, 4.25), sol("calb", "#5a3a22", .6), bevel=.05, parent=P); X["gx"] = []
    for i in range(7):
        x, y = -2.6 + 5.2 * (125 + 250 * (i % 4) + (125 if i > 3 else 0)) / 1000, 1.975 - 3.95 * (315 + 270 * (i // 4)) / 760; D = E(f"gx{i}", (x, -.06, y), P); m = sol("xred", "#d8281e", .4); [box((0, 0, 0), (1.35, .06, .17), m, (0, rad(a), 0), .03, D) for a in (45, -45)]; X["gx"].append(D)
    P = new("gtray"); lunch(P, 0, 0, 0, i=2); P = new("gmeat"); blob((0, 0, .5), .55, sol("meat", "#7a3f22", .5, var=.3, size=.5), 3, P, .12, 4); [blob((.3 * C(a), .3 * SN(a), .86), (.24, .24, .12), sol("sauce", "#b8281a", .2), 2, P, .1, 3) for a in (0, 2.1, 4.2)]
    P = new("gbench"); wd = boards("tab", "#8a5a30", "#c89a62", 3.0, k=0); box((0, 0, 1.35), (7, 1.5, .2), wd, bevel=.06, parent=P); [box((s * 2.9, 0, .65), (.24, 1.3, 1.3), ink, bevel=.04, parent=P) for s in (-1, 1)]
    P = new("gcrowd"); [dummy(x, y, 0, rot, i, P, ("happy", "grin", "smile")[i % 3]) for i, (x, y, rot) in enumerate(((-11, 6, 20), (-7.5, 7.5, 12), (-3.8, 8, 5), (3.8, 8, -5), (7.5, 7.5, -12), (11, 6, -20), (-14, 4, 28), (14, 4, -28)))]
    F.CUR[0] = None
VW.build_props = build_props
