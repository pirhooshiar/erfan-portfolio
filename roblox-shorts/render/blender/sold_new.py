"""Everything the long sandwich story needs on top of sold_space / sold_real: lunch table, seagull, flying classroom, number machine, remote, little Earth, jar, toaster fire, lamp, the big screen, Zorb's mom, Mr. Peterson."""
import math, random, os
import bpy, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector as V
import film as F, cast, villain_world as VW, sold_world as SW, sold_space as SP, sold_real as SR, real_sets as RS, toon_look as TL, hair_mop
from film import box, cyl, blob, mesh, light, text
from sold_space import KX, KS, E, picture, ring, lathe, tube, FT, horse, contract, rad, C, SN, PI
X = VW.X; T = SR.T; KP = 2800
sol = lambda n, c, r=.5, **k: RS.solid("n_" + n, c, r, **k)
# ---------------------------------------------------------------- the two new characters
MSK = "#6f9c47"  # one step off Zorb's green, so the face painter can tell them apart
cast.CAST["zmom"] = {**SW.P_(MSK, kind="jacket", cloth="#8a2c4a", tee="#b0642c", trim="#d8b04a", ink="#d8b04a", legs="#4a1c34", shoe="#9c3444", sole="#d8ccb0", bands=((.60, .66, "#d8b04a"),))}; VW.SCALE["zmom"] = 1.42
cast.CAST["peterson"] = SW.P_("#e2b896", kind="jacket", cloth="#6b5138", tee="#d8d2c4", trim="#8a6a48", ink="#8a2a20", legs="#3c3a40", shoe="#3a2618"); VW.SCALE["peterson"] = 1.08
SW.HAIR["peterson"] = (("#55524e", "#8c8882", "#c4c0b8"), "crop")
_bf = cast.block_face
def momface(kind):
    f = cast.tex("zmom_" + kind.replace("+", "_"))
    if os.path.exists(f): return f
    im = Image.open(SP.zface(kind)).convert("RGB"); N = im.size[0]; d = ImageDraw.Draw(im); K = (10, 14, 8)
    for cx, cy, r in ((.295, .445, .105), (.705, .445, .105), (.5, .350, .148)):  # long lashes
        for a in (-62, -38, 38, 62) if cx != .5 else (-58, -36, -14, 14, 36, 58): q = rad(a); d.line([((cx + r * SN(q) * .92) * N, (cy - r * C(q) * .92) * N), ((cx + r * SN(q) * 1.36) * N, (cy - r * C(q) * 1.30) * N)], fill=K, width=int(N * .015))
    b = Image.new("L", (N, N), 0); e = ImageDraw.Draw(b); [e.ellipse(((x - .07) * N, .585 * N, (x + .07) * N, .665 * N), fill=150) for x in (.17, .83)]; im.paste(Image.new("RGB", (N, N), (222, 96, 120)), None, b.filter(ImageFilter.GaussianBlur(N * .018))); im.save(f); return f
cast.block_face = lambda kind="smile": momface(kind) if cast.LOOK.get("skin") == MSK else _bf(kind)
_dr = VW.dress
def dress(r):
    if r.who != "zmom": return _dr(r)
    r.who = "zorb"
    try: _dr(r)
    finally: r.who = "zmom"
    before = set(bpy.data.objects); m = lambda n, c, **k: cast.mat("zm" + n, c, **k); hr, prl, cur = m("hair", "#8d86a8", rough=.85), m("pearl", "#f6efe2", rough=.2), m("curl", "#d8627e", rough=.5); sph = VW._sphere
    HP, NK = (0, 0, 4.97), (0, 0, 4.02)  # a silver-lilac set hairdo behind the crown, three curlers a side, a string of pearls
    for x, y, z, s in ((0, .26, 5.20, .42), (-.34, .20, 5.12, .30), (.34, .20, 5.12, .30), (-.56, .16, 4.86, .25), (.56, .16, 4.86, .25), (-.60, .18, 4.56, .20), (.60, .18, 4.56, .20), (0, .42, 4.72, .46)): cast.hang(sph((x * 1.18, y + .06, z), (s * 1.3, s * .9, s * 1.3), hr, 28), r.hairp, HP)
    for q in (-1, 1):
        for k, z in enumerate((4.50, 4.72, 4.94)): cast.hang(cast.limbbox((q * (.88 - .05 * k), -.04, z), (.17, .30, .17), cur, .06), r.hairp, HP)
    for i in range(15): a = rad(-84 + 12 * i); cast.hang(sph((.74 * SN(a), -.34 - .36 * C(a), 3.96 - .20 * C(a)), (.085,) * 3, prl, 14), r.body, (0, 0, 2))
    r.objs += [o for o in bpy.data.objects if o not in before]
VW.dress = dress
# ---------------------------------------------------------------- pictures
def lcd(s, w=900, h=420, sub=None, col=(255, 60, 40)):
    im = Image.new("RGB", (w, h), (18, 8, 8)); d = ImageDraw.Draw(im)
    if sub: d.text((w / 2, 74), sub, font=FT(78), anchor="mm", fill=(255, 214, 150))
    d.text((w / 2, h / 2 + (56 if sub else 0)), s, font=FT(h * 0.62 if sub else h * .5), anchor="mm", fill=col); return im
def slip(s, sub):
    im = Image.new("RGB", (900, 640), (248, 238, 212)); d = ImageDraw.Draw(im); d.rectangle((26, 26, 874, 614), outline=(170, 40, 30), width=12); d.text((450, 128), sub, font=FT(64), anchor="mm", fill=(60, 50, 50)); d.text((450, 350), s, font=FT(150), anchor="mm", fill=(180, 24, 24)); d.text((450, 528), "please wait", font=FT(56), anchor="mm", fill=(110, 100, 100)); return im
def globe_tex(n=1024):  # the whole Earth as a flat map
    nz = RS.noise_; h = np.asarray(Image.fromarray(nz(2048, (7, 4), 14, 8)).resize((2 * n, n))); f = np.asarray(Image.fromarray(nz(2048, 30, 15, 5)).resize((2 * n, n))); c = np.asarray(Image.fromarray(nz(2048, (9, 14), 17, 8)).resize((2 * n, n))); up = lambda a: a[..., None]; hx = RS.hx
    land = np.clip((h - .53) * 40, 0, 1); e = (np.array([20, 62, 130]) + up(np.clip((h - .42) * 6, 0, 1)) * np.array([24, 72, 74])) * up(1 - land) + (np.array([66, 104, 44]) + up(f) * np.array([104, 70, 36])) * up(land); cl = np.clip((c - .55) * 5, 0, 1) * .9; return RS.save("globe", e * up(1 - cl) + 242 * up(cl))
def ball(n, r, parent=None, glow=.25):  # a round Earth with a proper map on it
    N, K = 64, 32; vs = [(r * SN(PI * j / K) * C(2 * PI * i / N), r * SN(PI * j / K) * SN(2 * PI * i / N), r * C(PI * j / K)) for j in range(K + 1) for i in range(N + 1)]; fs = [(j * (N + 1) + i, (j + 1) * (N + 1) + i, (j + 1) * (N + 1) + i + 1, j * (N + 1) + i + 1) for j in range(K) for i in range(N)]
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; i_ = t.nodes.new("ShaderNodeTexImage"); i_.image = bpy.data.images.load(globe_tex(), check_existing=True); b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .55; t.links.new(i_.outputs[0], b.inputs["Base Color"]); t.links.new(i_.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    o = mesh(vs, fs, m, True, parent=parent); uv = o.data.uv_layers.new()
    for l in o.data.loops: j, i = divmod(l.vertex_index, N + 1); uv.data[l.index].uv = (i / N, 1 - j / K)
    return o
def stars(n=1536, seed=5):
    r = np.random.default_rng(seed); s = Image.new("L", (n, n)); d = ImageDraw.Draw(s)
    for _ in range(1700): x, y, q = r.random() * n, r.random() * n, r.choice((.7, 1.0, 1.4, 2.2), p=(.5, .3, .16, .04)); d.ellipse((x - q, y - q, x + q, y + q), fill=int(r.uniform(90, 255)))
    w = np.asarray(Image.fromarray(RS.noise_(1024, 5, 6, 6)).resize((n, n))); return Image.fromarray(np.clip(np.array([6, 8, 15]) + (w ** 3)[..., None] * np.array([52, 44, 74]) + np.asarray(s, np.float32)[..., None], 0, 255).astype(np.uint8))
def glass(name="n_glass", tint=(.93, 1, .97), edge=.42):  # clear, with bright edges: what is inside stays easy to see
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; o, mx, tr, g, w, mr = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeEmission"), N("ShaderNodeLayerWeight"), N("ShaderNodeMapRange"); tr.inputs[0].default_value = (*tint, 1); g.inputs[0].default_value = (.80, .93, .96, 1); g.inputs[1].default_value = .8; w.inputs[0].default_value = .30
    L(w.outputs["Facing"], mr.inputs[0]); mr.inputs[1].default_value = .35; mr.inputs[2].default_value = 1; mr.inputs[3].default_value = .03; mr.inputs[4].default_value = edge; L(mr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(g.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; m["fg"] = 1; return m
def fire(n, P, k=11, r=.5, h=1.5, seed=1):  # licking flames: three shells of stretched drops
    rn = random.Random(seed); L = []
    for c, e, s in (("#ff4a10", 1.5, 1.0), ("#ff9a1e", 1.9, .70), ("#ffe07a", 2.3, .42)):
        m = RS.glow(f"n_fire{c}", c, e) if f"n_fire{c}" not in bpy.data.materials else bpy.data.materials[f"n_fire{c}"]
        for i in range(k): a = 2 * PI * i / k + rn.random(); q = r * rn.uniform(.1, 1) * s; o = lathe([(0, 0), (.20, .10), (.26, .28), (.18, .55), (.07, .84), (0, 1.0)], m, 14, P, (q * C(a), q * SN(a) * .6 - (1 - s) * .25, 0)); o.visible_shadow = False; L.append((o, h * s * rn.uniform(.65, 1.15) * (1.15 - .5 * q / r), rn.uniform(0, 6.3), s))
    X[n] = L
def burn(n, t, k=1.0):
    for o, h, p, s in X[n]: u = .72 + .28 * SN(t * 17 + p) + .14 * SN(t * 31 + 2 * p); o.scale = (1.0 * k ** .6, 1.0 * k ** .6, max(.02, h * u * k)); o.rotation_euler = (.12 * SN(t * 9 + p), .20 * SN(t * 11 + p * 2), 0)
# ---------------------------------------------------------------- props
_props = VW.build_props
def build_props():
    _props(); INK, RD = (26, 14, 34), (190, 10, 30)
    def new(n): F.CUR[0] = n; return E(n, (0, 0, -80))
    wd = SR.om("n_wood", *(lambda q: (q[0], 2.4, q[1]))(RS.wood("nwood", "#5a3a20", "#a9804e", seed=12)), (.5, .8), .4, .3); st, ink, br = T("steel"), T("ink"), T("brass")
    cr, inn, ch, ham, gr = sol("crust", "#a8662a", .8, size=.6), sol("bread", "#f0d49a", .9, size=.5), sol("cheese", "#ffb51c", .35), sol("ham", "#e08a7e", .5, size=.4), sol("leaf", "#5fa83a", .5, size=.4)
    # the whole sandwich
    P = new("zsand")
    for z in (0, .52): box((0, 0, z), (1.5, 1.3, .20), cr, bevel=.09, parent=P); box((0, 0, z), (1.38, 1.18, .215), inn, bevel=.05, parent=P)
    blob((0, 0, .15), (.84, .74, .09), gr, 3, P, .35, 3); box((0, 0, .24), (1.42, 1.22, .10), ham, rot=4, bevel=.04, parent=P); box((0, 0, .34), (1.5, 1.32, .09), ch, bevel=.03, parent=P); [box((x, y, .34 - h / 2), (.24, .05, h), ch, bevel=.02, parent=P) for x, y, h in ((-.45, -.66, .34), (.15, -.67, .48), (.55, -.66, .26))]
    # the lunch table in the yard: bench wood, trays, apples, cartons
    P = new("ztable"); [box((0, y, 2.35), (10.4, .62, .16), wd, bevel=.04, parent=P) for y in (-.96, -.32, .32, .96)]; [box((s * 3.9, 0, 1.15), (.22, 2.0, 2.3), wd, bevel=.04, parent=P) for s in (-1, 1)]; box((0, 0, 1.0), (7.8, .2, .3), wd, bevel=.04, parent=P); [box((0, y, 1.25), (10.4, .8, .16), wd, bevel=.04, parent=P) for y in (2.0,)]; [box((s * 3.9, 2.0, .6), (.22, .6, 1.2), wd, bevel=.04, parent=P) for s in (-1, 1)]
    tr, ap, mk = sol("tray", "#3a7a94", .4), sol("apple", "#b8281e", .3, var=.2), sol("milk", "#efe9da", .6)
    for i, x in enumerate((-3.1, 0, 3.1)):
        D = E(f"zdish{i}", (x, -.2, 2.45), P); box((0, 0, .04), (2.1, 1.35, .10), tr, bevel=.05, parent=D); blob((-.68, .2, .30), .25, ap, i, D, .06, 3); cyl((-.68, .2, .5), (-.64, .2, .66), .02, .02, wd, 8, D); box((.72, .28, .42), (.40, .40, .68), mk, bevel=.03, parent=D); box((.72, .28, .84), (.42, .10, .20), mk, bevel=.02, parent=D); box((.72, .07, .42), (.30, .02, .30), sol("milkb", "#2c5fa8", .6), bevel=0, parent=D)
        box((.02, -.15, .18), (.74, .64, .12), cr, bevel=.05, parent=D) if i != 1 else [blob((.02 + .22 * C(a), -.1 + .2 * SN(a), .22), (.15, .15, .15), sol("tot", "#c88a34", .8, var=.2), k, D, .15, 2) for k, a in enumerate((0, 1.3, 2.6, 3.9, 5.2))]
    # the seagull
    P = new("zgull"); wt, gy, bk, yl = sol("gull", "#eceae4", .8, var=.06), sol("gullw", "#8d949c", .8, var=.10), sol("gullb", "#22242a", .7), sol("beak", "#e8a020", .4); blob((0, .1, 0), (.62, 1.05, .56), wt, 1, P, .02, 4); blob((0, -.92, .52), (.40, .44, .40), wt, 2, P, .01, 4); mesh([(-.40, .8, .1), (.40, .8, .1), (.52, 1.75, .16), (-.52, 1.75, .16), (0, .8, .30), (0, 1.8, .26)], [(0, 1, 2, 3), (0, 3, 5, 4), (1, 4, 5, 2), (0, 4, 1), (3, 2, 5)], wt, parent=P)
    lathe([(.15, 0), (.13, .28), (.08, .52), (0, .60)], yl, 18, P, (0, -1.24, .50)).rotation_euler = (rad(96), 0, 0); [blob((s * .24, -1.16, .66), (.10, .07, .11), bk, 3, P, 0, 3) for s in (-1, 1)]; [box((s * .24, -1.20, .80), (.22, .06, .05), bk, 0, .02, P) for s in (-1, 1)]; [cyl((s * .2, .2, -.5), (s * .22, .05, -1.05), .05, .04, yl, 10, P) for s in (-1, 1)]
    for s, n in ((-1, "zwl"), (1, "zwr")):
        W = E(n, (s * .45, .05, .22), P); q = [(0, -.55), (s * 1.5, -.75), (s * 2.7, -.10), (s * 3.3, .55), (s * 2.3, .62), (s * 1.2, .66), (0, .70)]; me = lambda pts, z0, z1, m: mesh([(x, y, z + abs(x) * .06) for z in (z0, z1) for x, y in pts], [tuple(range(len(pts)))[::-1], tuple(range(len(pts), 2 * len(pts)))] + [(i, (i + 1) % len(pts), (i + 1) % len(pts) + len(pts), i + len(pts)) for i in range(len(pts))], m, parent=W); me(q, -.05, .05, gy); me([(s * 2.45, -.24), (s * 2.72, -.12), (s * 3.34, .57), (s * 2.6, .64)], -.07, .07, bk)
    # what falls out of a school that hangs sideways: desks, chairs, books, one piano
    P = new("zfly"); X["zfly_d"] = []; dt, wh = sol("dtop", "#b98a52", .5, var=.16), sol("bookp", "#ece4d0", .9)
    for i in range(7):
        D = E(f"zdesk{i}", (0, 0, -80), P); box((0, 0, 1.5), (2.0, 1.4, .14), dt, bevel=.04, parent=D); box((0, .1, 1.25), (1.7, 1.1, .34), st, bevel=.03, parent=D); [cyl((x, y, 0), (x, y, 1.45), .05, .05, st, 10, D) for x in (-.9, .9) for y in (-.6, .6)]; box((0, 1.5, 1.0), (1.2, .9, .10), sol("seat", "#2f6a8a", .4), bevel=.04, parent=D); box((0, 1.95, 1.6), (1.2, .10, .7), sol("seat", "#2f6a8a", .4), bevel=.04, parent=D); [cyl((x, y, 0), (x, y, 1.0), .04, .04, st, 8, D) for x in (-.5, .5) for y in (1.1, 1.9)]; X["zfly_d"].append(D)
    X["zfly_b"] = []
    for i in range(12): B = E(f"zbook{i}", (0, 0, -80), P); c = ("#a83226", "#2c5fa8", "#3b7a4a", "#c9922e")[i % 4]; box((0, 0, 0), (.62, .84, .18), sol("bk" + c[1:], c, .7), bevel=.02, parent=B); box((.03, 0, 0), (.60, .80, .13), wh, bevel=0, parent=B); X["zfly_b"].append(B)
    P = new("zpiano"); pn = sol("piano", "#2a1610", .14, var=.25, spec=.8); box((0, .3, 2.1), (4.8, 1.3, 4.2), pn, bevel=.08, parent=P); box((0, -.75, 1.75), (4.8, 1.3, .5), pn, bevel=.08, parent=P); box((0, .3, 4.28), (5.1, 1.6, .16), pn, bevel=.05, parent=P); box((0, -.92, 2.04), (4.3, .85, .10), sol("ivory", "#f2ecdc", .3, var=.04), bevel=.02, parent=P); [box((-2.1 + .146 * i, -.92, 2.095), (.012, .85, .012), ink, bevel=0, parent=P) for i in range(1, 29)]; [box((-2.05 + .146 * i, -.74, 2.15), (.085, .50, .12), ink, bevel=.01, parent=P) for i in range(1, 28) if i % 7 in (0, 1, 3, 4, 5)]
    [box((s * 2.2, -1.1, .8), (.24, .24, 1.5), pn, bevel=.04, parent=P) for s in (-1, 1)]; box((0, -.37, 3.0), (2.0, .06, .9), wh, 0, .01, P); [cyl((x, -.35, .5), (x, -.75, .42), .07, .05, br, 12, P) for x in (-.2, .2)]
    P = new("zmug"); cyl((0, 0, 0), (0, 0, .62), .28, .30, sol("mug", "#efe9da", .4), 28, P); cyl((0, 0, .60), (0, 0, .635), .25, .25, sol("cof", "#3a1e10", .2), 24, P); ring(.18, .05, sol("mug", "#efe9da", .4), (.40, 0, .32), (PI / 2, 0, 0), P)
    # the waiting room: number machine, ticket, sign
    P = new("znum"); rd = sol("nred", "#a8281e", .35, var=.10); cyl((0, 0, 0), (0, 0, .15), 1.0, .9, st, 40, P); cyl((0, 0, .1), (0, 0, 4.0), .13, .13, st, 20, P); box((0, 0, 4.7), (1.5, .9, 1.6), rd, bevel=.22, parent=P); [setattr(text(s, (0, -.47, z), .26, T("cream"), ext=.02), "parent", P) for s, z in (("TAKE A", 5.14), ("NUMBER", 4.84))]; box((0, -.45, 4.42), (.95, .1, .14), ink, bevel=.02, parent=P); picture("nslip0", slip("4,000,005", "YOUR NUMBER"), .82, .58, P, (0, -.53, 4.10), .15)
    P = new("zticket"); picture("nslip1", slip("4,000,006", "YOUR NUMBER"), 1.9, 1.35, P, (0, 0, 0), .15); box((0, .03, 0), (1.9, .03, 1.35), T("cream"), bevel=0, parent=P)
    P = new("znow"); box((0, .15, 0), (4.6, .5, 2.5), T("sdark"), bevel=.12, parent=P); picture("nnow", lcd("1", 1000, 500, "NOW SERVING"), 4.1, 2.05, P, (0, -.115, 0), 1.2); [cyl((x, .1, 1.2), (x, .1, 9), .05, .05, st, 10, P) for x in (-1.8, 1.8)]
    # the remote that shrinks planets
    P = new("zremote"); box((0, 0, 0), (.62, .34, 1.5), T("sdark"), bevel=.10, parent=P); cyl((0, -.17, .34), (0, -.25, .34), .20, .18, RS.glow("n_rbt", "#ff3a20", 1.3), 28, P); [cyl((x, -.17, z), (x, -.21, z), .08, .08, (br, st)[k % 2], 14, P) for k, (x, z) in enumerate(((-.15, -.05), (.15, -.05), (-.15, -.32), (.15, -.32)))]; cyl((0, 0, .7), (0, 0, 1.35), .035, .03, st, 10, P); blob((0, 0, 1.42), .12, RS.glow("n_rtp", "#7af0ff", 2.0), 1, P, 0, 3)
    P = new("zbeam"); bm = glass("n_beam", (1, 1, 1), .35); bm.node_tree.nodes["Emission"].inputs[0].default_value = (.35, .95, 1, 1); bm.node_tree.nodes["Emission"].inputs[1].default_value = 1.6; X["zbeam_r"] = [ring(1.0, .05, RS.glow("n_bring", "#7af0ff", 2.2) if not i else bpy.data.materials["n_bring"], (0, 0, 0), (PI / 2, 0, 0), P, n=64) for i in range(5)]; [setattr(o, "visible_shadow", False) for o in X["zbeam_r"]]
    # the Earth on its stand, with its price
    P = new("zball"); X["zball_o"] = ball("n_ball", 1.0, P); P = new("zstand"); lathe([(0, 0), (.62, 0), (.60, .10), (.20, .20), (.14, .55), (.30, .66), (.38, .80), (.34, .80), (0, .62)], T("gold"), 40, P); box((.72, 0, -.24), (.05, 1.9, .5), T("cream"), bevel=.02, parent=P); q = text("1 SANDWICH", (.76, 0, -.24), .27, RS.glow("n_tg", "#5a1090", .6), (90, 0, 90), .01); q.parent = P
    # the jar and its lid
    P = new("zjar"); g = glass(); lathe([(0, .02), (1.12, .02), (1.22, .12), (1.22, 2.55), (1.12, 2.78), (.98, 2.86), (.98, 3.0)], g, 64, P); ring(1.13, .06, g, (0, 0, .06), (0, 0, 0), P, n=64); ring(.98, .05, g, (0, 0, 3.0), (0, 0, 0), P, n=64); box((1.28, 0, .40), (.05, 1.0, .52), T("cream"), bevel=.02, parent=P); X["zjar_t"] = q = text("$2", (1.32, 0, .40), .44, RS.glow("n_tj", "#b01020", .6), (90, 0, 90), .01); q.parent = P
    P = new("zlid"); lathe([(0, .30), (.95, .30), (1.08, .22), (1.08, -.02), (1.0, -.02), (1.0, .18), (0, .20)], T("gold"), 56, P); [box((1.09 * C(a), 1.09 * SN(a), .10), (.04, .05, .22), T("gold"), (0, 0, a), .01, P) for a in [2 * PI * i / 32 for i in range(32)]]
    # the kitchen: a steel counter, a toaster, noodles that should not be in there
    P = new("zkit"); box((0, 0, 1.25), (6.4, 1.7, 2.5), T("srib"), bevel=.06, parent=P); box((0, 0, 2.56), (6.7, 1.95, .14), st, bevel=.04, parent=P); [box((x, -.87, 1.3), (1.9, .06, 2.0), st, bevel=.03, parent=P) for x in (-2.1, 0, 2.1)]; [cyl((x - .5, -.96, 2.05), (x + .5, -.96, 2.05), .05, .05, br, 12, P) for x in (-2.1, 0, 2.1)]; cyl((-2.3, .1, 2.63), (-2.3, .1, 3.5), .55, .60, T("iron"), 36, P); cyl((-1.7, .1, 3.2), (-.9, .1, 3.4), .07, .07, ink, 12, P); cyl((2.35, .2, 2.63), (2.35, .2, 3.3), .22, .22, sol("salt", "#dcd6c8", .3), 20, P); cyl((2.35, .2, 3.3), (2.35, .2, 3.48), .23, .16, st, 20, P)
    P = new("ztoaster"); chm = sol("chrome", "#b8bcc2", .16, metal=.9, var=.06); box((0, 0, .62), (1.9, 1.05, 1.15), chm, bevel=.26, parent=P); box((0, 0, .06), (1.95, 1.1, .16), ink, bevel=.05, parent=P); [box((0, y, 1.20), (1.45, .20, .05), ink, bevel=.02, parent=P) for y in (-.22, .22)]; box((1.0, 0, .75), (.16, .30, .12), ink, bevel=.04, parent=P); nd = sol("nood", "#e8b850", .6, var=.12); rn = random.Random(3)
    for i in range(20): x = rn.uniform(-.62, .62); y = rn.choice((-.22, .22)); h = rn.uniform(.35, .85); tube([(x, y, 1.0), (x + rn.uniform(-.1, .1), y - .05, 1.2 + h * .6), (x + rn.uniform(-.25, .25), y - .2, 1.2 + h), (x + rn.uniform(-.4, .4), y - .45 - rn.random() * .2, 1.15 + h * .4)], .045, nd, P, 8)
    P = new("zfire"); fire("zfire_l", P)
    P = new("zlamp"); cyl((0, 0, 0), (0, 0, .16), .55, .50, br, 36, P); tube([(0, 0, .1), (0, 0, .8), (.12, 0, 1.4), (0, 0, 1.9)], .07, br, P); lathe([(.36, 2.5), (.78, 1.65)], sol("shade", "#c8702a", .7, var=.12), 40, P).data.materials[0].use_backface_culling = False; blob((0, 0, 1.85), (.26, .26, .32), RS.glow("n_blb", "#ffe2a0", 2.6), 1, P, 0, 3)
    P = new("ztagsale"); box((0, 0, 0), (1.7, .06, .8), sol("sale", "#c8281e", .5), bevel=.05, parent=P); [setattr(text("SALE", (0, -.05, 0), .54, T("cream"), ext=.02), "parent", P)]
    P = new("zhatch"); cyl((0, 0, .09), (0, 0, .11), 3.5, 3.5, RS.solid("n_hole", "#07080a", .9), 64, P); ring(3.55, .22, T("haz"), (0, 0, .14), (0, 0, 0), P, n=80); L = E("zhatch_l", (0, 3.6, .2), P); cyl((0, 0, 0), (0, 0, .22), 3.45, 3.45, T("srib"), 64, L); cyl((0, 0, .22), (0, 0, .30), 1.0, .9, T("steel"), 40, L); L.location = (0, 3.6, 3.4); L.rotation_euler = (rad(98), 0, 0)
    for n, a, b in (("zpaper3", [("TWO FRIENDS", 92, INK), ("(FRANKLIN + TREVOR)", 58, INK), ("for 1 soup", 96, RD)], "SOLD!"),): P = new(n); picture("zpap3", contract(a, b), 1.55, 2.0, P); box((0, .03, 0), (1.55, .03, 2.0), T("cream"), bevel=0, parent=P)
    P = new("zspark"); s_ = RS.glow("n_spk", "#ffe9a0", 3.0); [mesh([(0, -.02, 0), (.10 * C(a + .5), 0, .10 * SN(a + .5)), (1.0 * C(a), 0, 1.0 * SN(a)), (.10 * C(a - .5), 0, .10 * SN(a - .5))], [(0, 1, 2, 3)], s_, parent=P) for a in [2 * PI * i / 8 for i in range(8)]]
    F.CUR[0] = None
VW.build_props = build_props
# ---------------------------------------------------------------- the big screen that drops in front of the throne, with somebody's kitchen in it
_ship = VW.SETS["zship"]
def build_ship():
    _ship(); F.CUR[0] = "zship"; P = E("zscreen", (KS, 3.6, -60)); sd, sr = T("sdark"), T("srib"); x0, x1, z0, z1 = -5.3, 5.3, 5.0, 14.0
    for a, b, c, d in ((-9.4, -5.3, 0, 15), (5.3, 9.4, 0, 15), (-5.3, 5.3, 0, 5.0), (-5.3, 5.3, 14.0, 15)): box(((a + b) / 2, .2, (c + d) / 2), (b - a, .4, d - c), sr, bevel=0, parent=P)
    for x in (x0, x1): box((x, -.12, 9.5), (.55, .5, 9.5), sd, bevel=.12, parent=P); box((x * .945, -.10, 9.5), (.12, .3, 8.7), RS.glow("n_scf", "#8fe8ff", 1.6) if x < 0 else bpy.data.materials["n_scf"], bevel=.03, parent=P)
    for z in (z0, z1): box((0, -.12, z), (11.1, .5, .55), sd, bevel=.12, parent=P)
    for s in (-1, 1): [box((s * 7.4, -.1, 2.2 + 2.6 * k), (2.4, .3, 1.7), sd, bevel=.1, parent=P) for k in range(5)]; [cyl((s * 6.7 + s * .5 * q, -.3, 2.2), (s * 6.7 + s * .5 * q, -.42, 2.2), .15, .15, T(("brass", "red", "steel")[q]), 18, P) for q in range(3)]
    box((0, -.2, 3.3), (5.2, .3, 1.5), sd, bevel=.1, parent=P); picture("ncall", lcd("MOM", 900, 260, None, (255, 226, 150)), 4.6, 1.2, P, (0, -.37, 3.3), 1.2)
    n = 1024; im = Image.new("RGB", (n, n), (196, 168, 120)); d = ImageDraw.Draw(im)  # her kitchen: striped paper, a round window with a moon, a shelf with jars
    [d.rectangle((i * 64, 0, i * 64 + 32, n), fill=(208, 182, 136)) for i in range(16)]; d.ellipse((650, 90, 960, 400), fill=(96, 74, 46)); d.ellipse((675, 115, 935, 375), fill=(34, 40, 78)); d.ellipse((760, 165, 860, 265), fill=(236, 226, 196)); d.rectangle((40, 330, 400, 356), fill=(110, 76, 42)); [d.rounded_rectangle((60 + 84 * i, 222, 122 + 84 * i, 330), 14, fill=c) for i, c in enumerate(((150, 62, 54), (86, 126, 74), (206, 150, 62), (90, 100, 140)))]; d.rectangle((0, 720, n, n), fill=(120, 84, 50)); d.rectangle((0, 706, n, 730), fill=(236, 226, 204))
    picture("nkit", im.filter(ImageFilter.GaussianBlur(3)), 13.0, 11.0, P, (0, 5.0, 9.5), .55); light("AREA", (KS, -1, 12), 1, "#ffffff", 1)  # (kept tiny)
    X["zstat"] = s = picture("nstat", Image.fromarray((np.asarray(Image.fromarray((np.random.default_rng(2).random((150, 170)) * 255).astype(np.uint8)).resize((850, 750), Image.NEAREST))[..., None] * np.array([.8, .95, 1.0])).astype(np.uint8)), 10.6, 9.0, P, (0, .5, 9.5), 1.0)
    X["zdark"] = picture("nsky", stars(), 10.6, 10.6, None, (KS, 12 - .145, 8.2), .9); X["zdark"].location.z = -60; F.CUR[0] = None
VW.SETS["zship"] = build_ship
# ---------------------------------------------------------------- open space: the Earth, a small ship, the shrinking beam
def build_space():
    F.CUR[0] = "zspc"; b = picture("nspc", stars(2048, 9), 150, 150, None, (KP, 60, 0), 1.0); X["zbig"] = ball("n_big", 10.0, None, .30); X["zbig"].location = (KP, 0, 0); m = glass("n_air", (1, 1, 1), .55); m.node_tree.nodes["Emission"].inputs[0].default_value = (.35, .62, 1, 1); o = F.prim("uv", 64, 32); o.scale = (1.035,) * 3; F.link(o); o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.parent = X["zbig"]
    P = E("zmini", (KP - 5.4, -9, 8.6)); lathe([(0, -.42), (.6, -.40), (1.9, 0), (1.0, .34), (0, .42)], T("hull"), 48, P); ring(1.86, .07, T("brass"), (0, 0, 0), (0, 0, 0), P, n=64); SP.blob((0, 0, .34), (.72, .72, .56), T("glass"), 1, P, 0, 3); [SP.blob((1.35 * C(a), 1.35 * SN(a), -.20), .12, RS.glow(f"n_ml{i}", ("#ff5a7a", "#ffe07a")[i % 2], 2.2), 1, P, 0, 2) for i, a in enumerate([2 * PI * k / 10 for k in range(10)])]
    F.CUR[0] = None
VW.SETS["zspc"] = build_space
VW.MOOD["zspc"] = dict(hor="#05070d", top="#05070d", amb=.25, sun=("#fff2e0", 4.6, (.62, .60, -.46)), fog=("#05070d", 400, 900, .0), key=("#fff2e0", .0), rim=("#9cc4ff", .6)); VW.SETMOOD["zspc"] = "zspc"
