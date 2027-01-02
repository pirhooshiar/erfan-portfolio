"""In this world, everyone went blind: the town itself, a proper one. A main street with a road, kerbs, wide pavements, crossings, traffic and shops on both sides, in low golden sun. Three lives of the same street:
 tn_ok   before: parked cars, cafe tables, flower tubs, flags
 tn_bad  the day after: crashed cars, a fallen lamp, a burst hydrant, boarded and broken windows, rubbish, smoke, cracks, weeds
 tn_new  a year later: a rope along every wall, yellow bump tiles to follow with your feet, bells at the doors, mended windows, GLUG everywhere
TC = the middle of the road, which runs along +y; people walk on the pavements (9 to 14.4 from the middle)"""
import random, math, bpy, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import blind_world as BW, blind_city as BC_, sold_real as SR, real_sets as RS, villain_world as VW, film as F, gone_world as GW
from blind_world import ft, fit, pic, hx, X, E, box, cyl, blob, mesh, picture, lathe, tube, rad, C, SN, PI, sol, light, put, bottles, bottle
TC, RD, W2, KH, CS = 4400, 7.0, 15.2, .30, 1.32  # road half width, half the street, kerb height
def obj_(me, m, P, smooth=40):
    o = me; return o
def loft(name, secs, m, P, mirror=False, smooth=True):  # closed rings of points joined into a skin
    n = len(secs[0]); vs = [p for s in secs for p in s]; fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(secs) - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((len(secs) - 1) * n + j for j in range(n))]; o = mesh(vs, fs, m, parent=P); [setattr(q, "use_smooth", smooth) for q in o.data.polygons]; return o
def rr(w, h, z, y, r=.28, n=5):  # a rounded rectangle across the car at length y
    r = min(r, w * .99, h / 2 * .99); o = []
    for cx, cz, a0 in ((w - r, z + h - r, 0), (-w + r, z + h - r, 90), (-w + r, z + r, 180), (w - r, z + r, 270)): o += [(cx + r * C(rad(a0 + 90 * k / n)), y, cz + r * SN(rad(a0 + 90 * k / n))) for k in range(n + 1)]
    return o
def car(name, c, P0=None, taxi=False, crash=False, lights=False):
    """a small rounded toy-town car, nose toward -y, 5.6 long; crash = a crumpled bonnet, one wheel out, cracked glass"""
    P = E(name, (0, 0, 0), P0); P.scale = (CS,) * 3; b = sol("tcar" + c[1:], c, .18, var=.03); gl = sol("tcgl", "#22323e", .06, var=.03); ch = sol("tcch", "#d6dade", .18, metal=.9, var=.03); bk = sol("tcbk", "#17181b", .7, var=.1); k = .42 if crash else 0
    S = [(-2.8 + k * 1.6, .62, .46, .42), (-2.68 + k * 1.5, 1.02, .62, .40), (-2.3 + k, 1.14, .82 + k * .5, .36), (-1.5 + k * .3, 1.18, .94 + k * .9, .34), (-.9, 1.20, .98, .34), (.9, 1.20, 1.00, .34), (2.0, 1.18, .98, .36), (2.6, 1.10, .84, .40), (2.8, .80, .56, .46)]
    loft("b", [rr(w, h, z, y, .26) for y, w, h, z in S], b, P)
    T_ = [(-1.15, 1.02, .05, 1.28), (-.55, .93, .74, 1.28), (-.2, .90, .92, 1.28), (1.0, .90, .94, 1.28), (1.6, .93, .74, 1.28), (2.15, 1.02, .05, 1.28)]; loft("t", [rr(w, h, z, y, .24) for y, w, h, z in T_], b, P)
    for s in (-1, 1): [mesh([(s * (x0 + .035), y0, 1.44), (s * (x1 + .035), y1, 1.44), (s * (x1 - .04), y3, 2.02), (s * (x0 - .04), y2, 2.02)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], gl, parent=P) for x0, x1, y0, y1, y2, y3 in ((.935, .935, -.62, .32, -.28, .32), (.935, .94, .46, 1.56, .46, 1.18))]; box((s * 1.21, .2, .98), (.03, 3.2, .05), ch, bevel=.01, parent=P); box((s * 1.24, -.55, 1.45), (.24, .2, .18), b, bevel=.05, parent=P); box((s * 1.2, .55, 1.14), (.05, .3, .06), ch, bevel=.02, parent=P)
    for q, y0, y1 in ((-1, -1.06, -.42), (1, 2.06, 1.42)): mesh([(-.82, y0 + q * .045, 1.42), (.82, y0 + q * .045, 1.42), (.74, y1 + q * .045, 2.06), (-.74, y1 + q * .045, 2.06)], [(0, 1, 2, 3)[::q if q < 0 else 1] if q < 0 else (3, 2, 1, 0)], gl, parent=P).data.flip_normals() if q < 0 else mesh([(-.82, y0 + .045, 1.42), (.82, y0 + .045, 1.42), (.74, y1 + .045, 2.06), (-.74, y1 + .045, 2.06)], [(1, 0, 3, 2)], gl, parent=P)
    for s in (-1, 1):
        for y in (-1.72, 1.72):
            a = E("w", (s * 1.06, y + (k * .4 if y < 0 else 0), .50), P); a.rotation_euler = (0, 0, rad(28 if crash and y < 0 else 0)); [cyl((-.19, 0, 0), (.19, 0, 0), .50, .50, bk, 28, a), cyl((s * .15, 0, 0), (s * .215, 0, 0), .31, .29, ch, 24, a), cyl((s * .2, 0, 0), (s * .23, 0, 0), .09, .08, bk, 12, a)]
        blob((s * .78, -2.66 + k * 1.5, .86), (.20, .12, .19), RS.glow("tchl", "#fff4d2", 1.5 if lights else .7), 1, P, 0, 3); blob((s * .84, 2.66, .92), (.19, .09, .13), RS.glow("tctl", "#ff2a1c", .7), 1, P, 0, 3)
    box((0, -2.78 + k * 1.7, .52), (1.9, .18, .18), ch, bevel=.07, parent=P); box((0, 2.80, .52), (1.9, .16, .18), ch, bevel=.07, parent=P); box((0, -2.74 + k * 1.5, .76), (.86, .10, .18), bk, bevel=.04, parent=P)
    if taxi: box((0, .4, 2.34), (.9, .36, .26), RS.glow("tctx", "#ffe7a0", .9), bevel=.07, parent=P); picture("tctaxi", sgn(300, 80, "TAXI", "TitanOne", "#ffd23a", "#22252b"), .8, .2, P, (0, .215, 2.34), .5)
    if crash: m = sol("tccr", "#e8f4fa", .3, var=.02); [tube([(.1, -.80, 1.78), (.1 + .7 * C(a) * u, -.80 - .30 * 0 + .30 * SN(a) * u * .6, 1.78 + .34 * SN(a) * u) ], .008, m, P) for a in np.arange(0, 6.2, .5) for u in (.9,)]
    return P
def sgn(w, h, word, font, c, ink, line=None):
    im = Image.new("RGB", (w * 2, h * 2), c); d = ImageDraw.Draw(im); line and d.rounded_rectangle((6, 6, w * 2 - 7, h * 2 - 7), 14, outline=line, width=8); d.text((w, h), word, font=fit(font, word, w * 1.7, h * 1.5), anchor="mm", fill=ink); return im
def asphalt():  # clean dark road, worn paler where the wheels run
    n = 2048; y, x = np.mgrid[0:n, 0:n] / n; g = RS.noise_(n, 300, 3, 2); a = RS.hx("#55585f") * (.82 + .22 * RS.noise_(n, 5, 2, 5) + .22 * g)[..., None]; return SR.om("tnasp", RS.save("tnasp", a), 11, RS.save("tnasp_b", 255 * g), (.62, .85), .45, .3)
def paving():  # big pale slabs laid in rows
    n = 2048; kx, ky = 4, 6; y, x = np.mgrid[0:n, 0:n] / n; r = np.random.default_rng(5); row = (y * ky).astype(int); u = (x * kx + (row % 2) * .5) % kx; col = u.astype(int); fu, fv = u % 1, (y * ky) % 1; e = np.minimum(np.minimum(fu, 1 - fu) * 1.5, np.minimum(fv, 1 - fv)); g = np.clip((e - .012) / .02, 0, 1)[..., None]; p = np.array([RS.hx(c) for c in ("#cfc3b2", "#d8cebd", "#c5b9a8", "#dcd0bb")]); a = p[r.integers(0, 4, (ky, kx))[row, col]] * (.88 + .18 * RS.noise_(n, 30, 5, 5))[..., None]; return SR.om("tnpav", RS.save("tnpav", a * g + RS.hx("#8f8576") * (1 - g)), 8, RS.save("tnpav_b", 215 * g[..., 0] + 40 * RS.noise_(n, 120, 3, 3)), (.5, .8), .55, .35)
def tree(n, x, y, s=1, seed=0):
    b = SR.T("bark"); P = E(n, (x, y, KH)); cyl((0, 0, 0), (.1, 0, 4.9 * s), .28, .17, b, 14, P, .12, 6, seed); [cyl((.08, 0, (3.4 + .5 * k) * s), (1.5 * C(a), 1.5 * SN(a), (5.8 + .3 * k) * s), .10, .05, b, 9, P, .08, 4, k) for k, a in enumerate((.3, 2.2, 4.2))]; r = random.Random(seed); SR.leaves(n + "l", [(r.uniform(-1.5, 1.5) * s, r.uniform(-1.5, 1.5) * s, (6.3 + r.uniform(-.7, 2.1)) * s, r.uniform(.8, 1.35) * s) for _ in range(12)], 15000, P, seed, .18, ("#2f7020", "#64ac30", "#c8d850")); [box((0, 0, .03), (1.9, 1.9, .05), sol("bciron", "#3a3f46", .5, metal=.5, var=.1), bevel=.02, parent=P)]; VW.wm(lambda t: setattr(P, "rotation_euler", (rad(.7 * SN(t * 1.1 + x)), rad(.6 * SN(t * .8 + y)), 0))); return P
def lamp(x, y, s, P0=None):
    m = sol("bcgreen", "#17493f", .35, metal=.3, var=.06); P = E("tnlp", (x, y, KH), P0); lathe([(0, 0), (.36, 0), (.36, .25), (.20, .5), (.16, 1.1), (.10, 1.3), (.08, 7.4), (.14, 7.5), (.14, 7.7), (0, 7.7)], m, 20, P); tube([(0, 0, 7.3), (s * .5, 0, 8.1), (s * 1.3, 0, 8.1), (s * 1.5, 0, 7.7)], .05, m, P); lathe([(0, 0), (.10, 0), (.48, -.42), (.45, -.44), (0, -.1)], m, 24, P, (s * 1.5, 0, 7.75)); blob((s * 1.5, 0, 7.32), .22, RS.glow("bcbulb", "#fff0c8", 2.2), 1, P, 0, 2); return P
def signal(x, y, rz, P0=None, on=True):  # a traffic light
    m = sol("tnsig", "#2b2f36", .4, metal=.3, var=.05); P = E("tnsg", (x, y, KH), P0); P.rotation_euler = (0, 0, rad(rz)); cyl((0, 0, 0), (0, 0, 5.2), .12, .10, m, 14, P); box((0, -.1, 5.9), (.66, .5, 1.7), m, bevel=.1, parent=P)
    for k, c in enumerate(("#ff2a1c", "#ffb020", "#2fd05a")): blob((0, -.36, 6.42 - .52 * k), (.19, .08, .19), RS.glow("tnl%d%d" % (k, on and k == 2), c, 2.4 if on and k == 2 else .10), 1, P, 0, 3); box((0, -.50, 6.64 - .52 * k), (.46, .36, .05), m, bevel=.02, parent=P)
    return P
def table(x, y, P0, c):  # a cafe table with a parasol and two chairs
    P = E("tncf", (x, y, KH), P0); w = sol("tnwht", "#f6f1e6", .4, var=.04); i = sol("bciron", "#3a3f46", .5, metal=.5, var=.1); cyl((0, 0, 1.55), (0, 0, 1.65), .85, .85, w, 32, P); cyl((0, 0, 0), (0, 0, 5.2), .05, .05, i, 12, P); cyl((0, 0, 0), (0, 0, .08), .5, .45, i, 24, P); n = 12; cs = [sol("aw" + q[1:], q, .75, var=.05) for q in (c, "#fff6e4")]
    for k in range(n): a, b = 2 * PI * k / n, 2 * PI * (k + 1) / n; mesh([(0, 0, 5.35), (1.9 * C(a), 1.9 * SN(a), 4.45), (1.9 * C(b), 1.9 * SN(b), 4.45), (1.9 * C(a), 1.9 * SN(a), 4.22), (1.9 * C(b), 1.9 * SN(b), 4.22)], [(0, 1, 2), (1, 3, 4, 2)], cs[k % 2], parent=P)
    for s in (-1, 1): box((0, s * 1.35, .95), (.85, .8, .10), cs[0], bevel=.04, parent=P); box((0, s * 1.72, 1.6), (.85, .08, 1.0), cs[0], bevel=.04, parent=P); [cyl((a, s * 1.35 + b, 0), (a, s * 1.35 + b, .92), .04, .04, i, 8, P) for a in (-.34, .34) for b in (-.32, .32)]
    lathe([(0, 0), (.16, 0), (.20, .26), (.18, .26), (.14, .04), (0, .04)], w, 20, P, (.3, .2, 1.65)); return P
def tub(x, y, P0, sd): P = E("tntb", (x, y, KH), P0); lathe([(0, 0), (.55, 0), (.72, .8), (.78, .85), (.78, .95), (.64, .95), (0, .8)], SR.T("stone"), 28, P); SR.leaves("tntb%d%d%d" % (x, y, sd), [(.35 * C(a), .35 * SN(a), 1.15, .42) for a in range(6)], 900, P, sd, .12, ("#2f6a24", "#4f9a34", "#8ac04a")); SR.leaves("tntf%d%d%d" % (x, y, sd), [(.35 * C(a), .35 * SN(a), 1.28, .44) for a in range(6)], 300, P, sd + 1, .13, (("#c81e3a", "#f0485a", "#ff8a8a"), ("#e07a10", "#ffb02a", "#ffe06a"), ("#7a3ab8", "#a86ae0", "#d8b0ff"))[sd % 3])
def crossing(y, P): [box((TC + x, y, .012), (.62, 3.4, .02), sol("tnpaint", "#f4f1e8", .7, var=.06), bevel=0, parent=P) for x in np.arange(-6.3, 6.4, 1.14)]
def smoke(name, P, x, y, z, s, seed, h=24, dens=.9):  # a leaning column of dark smoke: soft see-through puffs, which drift up
    k = "tnsmoke"; m = bpy.data.materials.get(k)
    if not m:
        m = bpy.data.materials.new(k); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; L = t.links.new; b = t.nodes["Principled BSDF"]; t.nodes.remove(b); o = next(q for q in t.nodes if q.type == "OUTPUT_MATERIAL"); tr, df, mx = N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfDiffuse"), N("ShaderNodeMixShader"); df.inputs[0].default_value = (.045, .042, .048, 1); lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .7; nz.inputs["Detail"].default_value = 5; g = N("ShaderNodeNewGeometry"); L(g.outputs["Position"], nz.inputs["Vector"]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .15, .85, .62, 0; L(lw.outputs["Facing"], r.inputs[0]); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(r.outputs[0], mu.inputs[0]); L(nz.outputs[0], mu.inputs[1]); m2 = N("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = 1.6; m2.use_clamp = True; L(mu.outputs[0], m2.inputs[0]); L(m2.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(df.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"
    r = random.Random(seed); B = []
    for i in range(30):
        u0 = i / 30; o = blob((0, 0, 0), 1, m, 1, P, 0, 3); o.visible_shadow = False; B.append((o, u0, r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(.8, 1.2)))
    def mv(t):
        for o, u0, a, b, q in B: u = (u0 + t * .05) % 1; w = s * (1.0 + 2.5 * u) * q * min(1, (1 - u) * 5) * min(1, u * 9 + .2); o.location = (x + a * s * (1 + 2 * u) + 3.2 * u * u * s, y + b * s, z + h * u); o.scale = (w, w, w * 1.15)
    VW.wm(mv); mv(0)
def crack(x, y, z, L_, seed, P, rot=0):  # a jagged split in the ground
    r = random.Random(seed); p = [(0, 0)]; a = rad(rot)
    while len(p) < 9: q = a + r.uniform(-.8, .8); p.append((p[-1][0] + L_ / 8 * C(q), p[-1][1] + L_ / 8 * SN(q)))
    m = sol("tncrk", "#17161a", .95, var=.1); w = [.02] + [r.uniform(.07, .2) for _ in range(7)] + [.02]; vs = [(x + u, y + v + s * w[i], z) for i, (u, v) in enumerate(p) for s in (-1, 1)]; mesh(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(8)], m, parent=P)
def shopf(W, Y):  # where the front of every shop is: [(side, y, width, number)]
    return [(s, y, w, n) for s, y, w, n in W]
def build():
    F.CUR[0] = "btown"; BC_.WALL = dict(b0=BC_.brick(1, ("#c8644a", "#b8573c", "#d47a56", "#c05a40")), b1=BC_.brick(2, ("#d8b288", "#c9a070", "#e2c29a", "#d0a87c"), "#efe6d4"), b2=BC_.brick(3, ("#9a5a5c", "#8a4c50", "#a86460", "#7e444a")), p0=BC_.plast(1, "#fbe0a6"), p1=BC_.plast(2, "#f8ba90"), p2=BC_.plast(3, "#cfe8d4"), p3=BC_.plast(4, "#b4d8ee")); st = SR.T("stone"); r = random.Random(2)
    box((TC, 50, -.25), (2 * RD, 230, .5), asphalt(), bevel=0); pt = sol("tnpaint", "#f4f1e8", .7, var=.06); [box((TC, y, .012), (.16, 2.2, .02), pt, bevel=0) for y in np.arange(-40, 120, 4.4) if not (-13 < y < -6 or 27 < y < 34)]; [box((TC + s * (RD - .45), 50, .012), (.12, 230, .02), sol("tnyel", "#f0b428", .7, var=.06), bevel=0) for s in (-1, 1)]; crossing(-9.5, None); crossing(30.5, None); pv = paving(); W = []
    for s in (-1, 1):
        box((TC + s * (RD + .16), 50, KH / 2 - .05), (.34, 230, KH + .1), st, bevel=.06); box((TC + s * (RD + (W2 - RD) / 2 + .3), 50, KH / 2 - .06), (W2 - RD - .1, 230, KH + .1), pv, bevel=.02); box((TC + s * (RD - .16), 50, .008), (.34, 230, .02), SR.T("conc"), bevel=0)
        y = -24
        for k in range(12): w = (8.2, 9.2, 7.8, 9.6, 8.4)[(k + (s > 0) * 2) % 5]; i = (k * 2 + (s > 0) + 2) % 10 if k < 6 else (k * 3 + (s > 0) * 5) % 10; q = BC_.shop(i, TC + s * W2, y + w / 2, -90 * s, w - .06, k > 5); q.location.z = KH; W.append((s, y + w / 2, w, i)); y += w
        [tree("tnt%d%d" % (s > 0, j), TC + s * 8.3, yy, sc, j + (s > 0) * 7) for j, (yy, sc) in enumerate(((10.5, .80), (25, .9), (41, 1.0), (58, 1.05), (76, 1.0)) if s > 0 else ((7.5, .86), (23, .95), (37, 1.0), (52, 1.05), (70, 1.0)))]; [lamp(TC + s * 7.9, yy, -s) for yy in ((4, 18, 47, 66) if s > 0 else (-2, 15, 45, 62))]
        signal(TC + s * 7.75, 27.6 if s > 0 else -12.2, 0 if s > 0 else 180)
    X["tnshops"] = W
    # the far end: a clock tower, hills, clouds
    P = E("tntow", (TC + .5, 112, 0)); w0 = BC_.WALL["p0"]; [box((0, 0, z), (q, q, h), m, bevel=.1, parent=P) for z, q, h, m in ((14, 9, 28, w0), (28.3, 10, .8, st), (32.4, 8, 7.4, w0), (36.4, 9, .7, st))]; mesh([(-4.5, -4.5, 36.8), (4.5, -4.5, 36.8), (4.5, 4.5, 36.8), (-4.5, 4.5, 36.8), (0, 0, 48)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], sol("bcroof", "#2f8f88", .5, var=.12), parent=P)
    im = Image.new("RGB", (512, 512), "#fff7e2"); d = ImageDraw.Draw(im); d.ellipse((8, 8, 504, 504), outline="#3a2a1a", width=20); [d.line((256 + 200 * SN(a), 256 - 200 * C(a), 256 + 228 * SN(a), 256 - 228 * C(a)), fill="#3a2a1a", width=16) for a in [k * PI / 6 for k in range(12)]]; d.line((256, 256, 256 + 110 * SN(.9), 256 - 110 * C(.9)), fill="#3a2a1a", width=24); d.line((256, 256, 256 + 180 * SN(-.3), 256 - 180 * C(-.3)), fill="#3a2a1a", width=14); m = pic("bcclock", im, .4); n = 48; o = mesh([(3 * C(2 * PI * k / n), 0, 3 * SN(2 * PI * k / n)) for k in range(n)], [tuple(range(n))], m, loc=(0, -4.06, 32.4), parent=P); u = o.data.uv_layers.new(); [setattr(u.data[k], "uv", (.5 + .5 * C(2 * PI * k / n), .5 + .5 * SN(2 * PI * k / n))) for k in range(n)]
    SR.leaves("tnhill", [(TC + r.uniform(-110, 110), r.uniform(150, 205), r.uniform(-4, 15), r.uniform(9, 17)) for _ in range(50)], 50000, None, 3, 1.5, ("#3f7a4a", "#7aae5a", "#d0d080"))
    for s in (-1, 1): box((TC + s * 41.8, 100, 7), (46, 80, 14), BC_.WALL["p1"], bevel=.1)
    for i, (x, y, z, s) in enumerate(((-34, 230, 66, 34), (30, 240, 92, 40), (4, 250, 124, 34), (-70, 230, 112, 40), (72, 230, 58, 34))): me = mesh([(-s, 0, -s * .42), (s, 0, -s * .42), (s, 0, s * .42), (-s, 0, s * .42)], [(0, 1, 2, 3)], BW.VW_cloud(i + 2), loc=(TC + x, y, z)); a = me.data.attributes.new("cp", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", [-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]); VW.wm(lambda t, o=me, x0=TC + x: setattr(o.location, "x", x0 + t * .5))
    F.CUR[0] = None
def states():  # built with the props, so a shot shows one with use()
    if "btown" not in F.COL: return
    W = X["tnshops"]; B = bottles(); wd = GW.boards("bcwood", "#8c5426", "#c98c4c", 2.0, k=3, seed=4); st = SR.T("stone"); R_ = random.Random(7)
    # before
    F.CUR[0] = "tn_ok"; [setattr(car("tc%d" % i, c, taxi=i == 2), "location", (TC + s * 5.2, y, 0)) for i, (c, s, y) in enumerate((("#2f8fd0", 1, 8), ("#e8473a", -1, 10.5), ("#ffc61e", 1, 20), ("#f4efe2", -1, 20), ("#3fae7a", 1, 46), ("#8a56c8", -1, 42)))]; [table(TC + s * 13.1, y, None, c) for s, y, c in ((1, 9.0, "#e8473a"), (1, 14, "#e8473a"), (-1, 12.8, "#2f8fd0"), (-1, 27, "#3fae7a"))]; [tub(TC + s * (x + 1.8), y, None, i) for i, (s, x, y) in enumerate(((1, 6.3, -1), (-1, 6.3, 2.5), (1, 6.3, 7), (-1, 6.3, 11.5), (1, 12.5, 13.5), (-1, 12.5, -3), (1, 6.3, 24), (-1, 6.3, 28)))]
    cs = [sol("bcfg%d" % k, c, .7, var=.04) for k, c in enumerate(("#e5382c", "#ffc02e", "#2f9fd8", "#45b060", "#fff3dc"))]
    for j, y in enumerate((4, 18, 34, 50, 66)): p = [(TC + W2 * (2 * k / 36 - 1), y, 13.6 - 2.4 * (1 - (2 * k / 36 - 1) ** 2)) for k in range(37)]; tube(p, .025, cs[4]); [mesh([(a[0] - .26, a[1], a[2]), (a[0] + .26, a[1], a[2]), (a[0], a[1] - .05, a[2] - .72)], [(0, 1, 2)], cs[k % 5]) for k, a in enumerate(p[1:-1])]
    hydrant(TC - 7.9, -5.4)
    # the day it all went dark, and the weeks after
    F.CUR[0] = "tn_bad"; Q = lambda i, c, x, y, rz, rx=0, ry=0, z=0, **k: (lambda o: (setattr(o, "location", (TC + x, y, z)), setattr(o, "rotation_euler", (rad(rx), rad(ry), rad(rz)))))(car("tb%d" % i, c, **k))
    Q(0, "#2f8fd0", 6.6, 4.2, 30, crash=True, z=.14, ry=-4); Q(1, "#e8473a", -3.0, 6.0, -64, crash=True); Q(2, "#ffc61e", -6.4, 14.5, 200, taxi=True, crash=True); Q(3, "#f4efe2", 2.6, 19.5, 96, ry=180, z=3.28); Q(4, "#3fae7a", 1.0, 32, 24, crash=True); Q(5, "#8a56c8", -4.2, 42, 120, crash=True); Q(6, "#ff8a3c", 12.4, 16.0, 78, crash=True, z=.3)
    l = lamp(0, 0, -1); l.location = (TC - 8.0, 1.5, .5); l.rotation_euler = (rad(76), rad(8), rad(-58)); s = signal(0, 0, 0, on=False); s.location = (TC - 3.5, -1.5, .25); s.rotation_euler = (rad(70), 0, rad(60)); hydrant(TC - 8.4, -4.6, 24); water(TC - 7.9, -5.4)
    for i, (x, y, q, a) in enumerate(((.4, -3, 7, 30), (-3, 1, 9, 80), (3, 9, 8, 120), (-1, 19, 9, 50), (-10.8, 5, 6, 100), (11.3, 7, 6, 70))): [crack(TC + x + .3 * j, y + .5 * j, .026 if abs(x) < 5 else KH + .012, q * (1 - .35 * j), i * 3 + j, None, a + 55 * j) for j in (0, 1)]
    for i, (s, y, w, n) in enumerate(W):
        if y > 62: continue
        front(s, y, w, n, i, wd)
    tc = [sol("tnbag%d" % k, c, .35, var=.08) for k, c in enumerate(("#26282e", "#2f3a34", "#3a3440"))]; pp = [sol("tnpap%d" % k, c, .8, var=.06) for k, c in enumerate(("#efe9da", "#d9cfb8", "#e6d0c0", "#c9d6dc"))]
    for i in range(34): s = R_.choice((-1, 1)); x, y = s * R_.uniform(13.0, 14.3), R_.uniform(-3, 44); blob((TC + x, y, KH + .34), (R_.uniform(.35, .6), R_.uniform(.35, .55), R_.uniform(.34, .5)), tc[i % 3], i, None, .14, 3)
    for i in range(260): x, y = R_.uniform(-14.4, 14.4), R_.uniform(-17, 46); a = R_.uniform(0, 6.3); w = R_.uniform(.14, .32); z = (.03 if abs(x) < RD else KH + .03) + R_.uniform(0, .05); mesh([(TC + x + w * C(a + k * PI / 2) * (1.3 if k % 2 else 1), y + w * SN(a + k * PI / 2), z + (.10 * (k == 1))) for k in range(4)], [(0, 1, 2, 3)], pp[i % 4])
    for i in range(46): x, y = R_.uniform(-13.8, 13.8), R_.uniform(-14, 30); o = E("bl", (TC + x, y, (.0 if abs(x) < RD else KH) + .17)); o.rotation_euler = (rad(90), 0, R_.uniform(0, 6.3)); o.scale = (.6,) * 3; [put(me, (0, 0, -.7), 0, 1, o) for me in B[i % 4][:3]]
    for i, (x, y, rz) in enumerate(((-11, 1.0, 20), (13.6, -5.0, 110), (-10.4, 14, 70), (13.2, 18, 30))): D = E("tncr", (TC + x, y, KH + .55)); D.rotation_euler = (rad(90 if i % 2 else 0), rad(14), rad(rz)); [box(p, q, wd, bevel=.02, parent=D) for p, q in (((0, .62, 0), (2, .08, .8)), ((0, -.62, 0), (2, .08, .8)), ((1, 0, 0), (.08, 1.3, .8)), ((-1, 0, 0), (.08, 1.3, .8)), ((0, 0, -.38), (2, 1.3, .08)))]
    SR.leaves("tnweed", [(TC + s * (RD + .4 + R_.uniform(-.2, .2)), y, KH + .1, R_.uniform(.18, .38)) for s in (-1, 1) for y in np.arange(-16, 50, 1.3)], 9000, None, 5, .13, ("#4a5a24", "#7a8a34", "#a8a04a"))
    [smoke("tnsm%d" % i, None, TC + x, y, z, s, i, h) for i, (x, y, z, s, h) in enumerate(((4.9, .8, 1.6, .50, 9), (11, 44, 12, 2.0, 46), (-15, 66, 12, 2.8, 60), (16, 84, 12, 3.0, 66)))]; fire(TC + 5.0, 1.0, 1.5, .6); fire(TC + 13.6, 44, 9, 1.3)
    ft_ = E("tnft", (TC - 9.0, 24, .4)); ft_.rotation_euler = (0, rad(78), rad(12)); tr_ = tree("tnfall", 0, 0, 1.0, 9); tr_.parent = ft_; tr_.location = (0, 0, 0)
    bk = [sol("tnbrk%d" % k, c, .9, var=.12) for k, c in enumerate(("#b4553a", "#9c4630", "#c8785a", "#cfc4b2"))]
    for x, y, r0 in ((13.2, 1.6, 1.2), (12.6, 8.0, 1.6), (-12.8, 3.0, 1.6), (-12.4, 12.0, 1.4), (13.0, 22.0, 1.6), (3.6, -3.2, .8)):
        for i in range(int(46 * r0)): a, q = R_.uniform(0, 6.3), r0 * R_.random() ** .7; h = max(0, 1 - q / r0) * r0 * .7; o = box((TC + x + q * C(a), y + q * SN(a), (KH if abs(x) > RD else 0) + .1 + h * R_.random()), (.52, .26, .2), bk[i % 4], bevel=.02); o.rotation_euler = (R_.uniform(-.5, .5), R_.uniform(-.5, .5), R_.uniform(0, 3.1))
    # a year later: people found a way
    F.CUR[0] = "tn_new"; rp = sol("bcrope", "#f0cf86", .9, var=.1); bp = sol("tnbump", "#ffc21e", .55, var=.06); gd = sol("bcgold", "#e0a93a", .25, metal=.9, var=.03)
    for s in (-1, 1):
        ys = list(range(-20, 76, 7)); [(cyl((TC + s * 9.3, y, KH), (TC + s * 9.3, y, KH + 2.9), .12, .10, wd, 12), blob((TC + s * 9.3, y, KH + 3.0), .17, gd, 1, None, 0, 2)) for y in ys]; [tube([(TC + s * 9.3, y + 7 * k / 10, KH + 2.72 - .36 * SN(PI * k / 10)) for k in range(11)], .065, rp) for y in ys[:-1]]
        box((TC + s * 10.3, 30, KH + .005), (.9, 100, .03), bp, bevel=0); n = 0
        vs, fs = [], []
        for y in np.arange(-19, 50, .30):
            for x in (-.28, 0, .28): b = len(vs); vs += [(TC + s * 10.3 + x + .085 * C(k * PI / 4) * q, y + .085 * SN(k * PI / 4) * q, KH + .02 + h) for q, h in ((1, 0), (.7, .045)) for k in range(8)]; fs += [(b + k, b + (k + 1) % 8, b + 8 + (k + 1) % 8, b + 8 + k) for k in range(8)] + [tuple(b + 8 + k for k in range(8))]
        mesh(vs, fs, bp)
    for i, (s, y, w, n) in enumerate(W):
        if y > 50: continue
        q = -1 if n % 2 else 1; dx = q * (w / 2 - .7 - 1.25); P = E("tnbell", (TC + s * W2, y, KH)); P.rotation_euler = (0, 0, rad(-90 * s)); tube([(dx - q * 1.5, -.5, 4.9), (dx - q * 1.5, -1.15, 5.0), (dx - q * 1.5, -1.2, 4.8)], .035, gd, P); lathe([(0, .3), (.08, .3), (.16, .1), (.26, -.06), (.24, -.06), (0, .2)], gd, 20, P, (dx - q * 1.5, -1.2, 4.5)); tube([(dx - q * 1.5, -1.2, 4.45), (dx - q * 1.5, -1.2, 3.1)], .025, rp, P)
    c2 = (("#d8261c", 1, 10.6), ("#d8261c", -1, 20.5), ("#d8261c", 1, 32)); [setattr(vend(), "location", (TC + s * 13.8, y, KH)) for _, s, y in c2]; [banner(TC + s * 7.9, y, s) for s, y in ((1, 4), (1, 18), (-1, -2), (-1, 15), (1, 47), (-1, 45))]; [setattr(car("tn%d" % i, c), "location", (TC + s * 5.2, y, 0)) for i, (c, s, y) in enumerate((("#8fb4c8", 1, 27), ("#c8a890", -1, 33)))]; [tub(TC + s * (x + 1.8), y, None, i) for i, (s, x, y) in enumerate(((1, 6.3, 7), (-1, 6.3, 2.5), (-1, 6.3, 19), (1, 6.3, 24)))]; hydrant(TC - 7.9, -5.4)
    for i, (s, y, h) in enumerate(((1, -1.0, 2), (-1, 6.5, 3), (-1, 24, 2))):
        for j in range(h): D = E("tncg", (TC + s * 14.1, y, KH + j * 1.0)); D.rotation_euler = (0, 0, rad(90 + 4 * j)); [box((0, q * .62, .28), (2.0, .08, .5), wd, bevel=.02, parent=D) for q in (-1, 1)]; [box((q * 1.0, 0, .28), (.08, 1.3, .5), wd, bevel=.02, parent=D) for q in (-1, 1)]; box((0, 0, .06), (2.0, 1.3, .08), wd, bevel=.01, parent=D); [bottle(B, (a + j) % 4, (-.72 + .48 * a, -.32 + .62 * b, .1), D, .62) for a in range(4) for b in range(2) if j == h - 1]
    F.CUR[0] = "mvcar"; X["mvc"] = [car("mv%d" % i, c, lights=True) for i, c in enumerate(("#ff8a3c", "#37b6a8", "#f4efe2"))]; F.CUR[0] = None
def hydrant(x, y, tilt=0): D = E("tnhy", (x, y, KH)); D.rotation_euler = (rad(tilt), rad(tilt), 0); ye = sol("bcyel", "#f2b21c", .35, var=.05); lathe([(0, 0), (.42, 0), (.42, .14), (.28, .2), (.28, 1.2), (.34, 1.25), (.34, 1.35), (.24, 1.6), (.09, 1.75), (.09, 1.88), (0, 1.9)], ye, 24, D); cyl((-.46, 0, .92), (.46, 0, .92), .13, .13, ye, 16, D)
def water(x, y):  # a burst main: drops going up and falling in a ring
    m = sol("tnwat", "#dff2fb", .08, var=.02); m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.6, .85, 1, 1); m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .25; r = random.Random(1); D = [(blob((0, 0, 0), 1, m, 1, None, 0, 2), r.random(), r.uniform(0, 6.3), r.uniform(.3, 2.0), r.uniform(8.5, 11.5), r.uniform(.05, .15)) for _ in range(170)]; box((x + .6, y + .4, KH + .012), (5.2, 4.4, .02), sol("tnpud", "#5f7f92", .03, var=.02), bevel=.9 if 0 else .01)
    def mv(t):
        for o, p, a, v, u, s in D: q = ((t / 1.5 + p) % 1) * 1.9; z = u * q - 5.6 * q * q; o.location = (x + v * q * C(a), y + v * q * SN(a), KH + max(0, z)); o.scale = (s, s, s * 1.8 if z > 0 else s * .3)
    VW.wm(mv)
def fire(x, y, z, s):  # licking flames
    ms = [RS.glow("tnfi%d" % k, c, e) for k, (c, e) in enumerate((("#ff5a10", 2.2), ("#ffa020", 2.6), ("#ffe27a", 3.0)))]; r = random.Random(int(x * 3)); D = [(mesh([(-.5, 0, 0), (-.34, 0, .5), (-.1, 0, .9), (0, 0, 1.5), (.14, 0, .85), (.36, 0, .45), (.46, 0, 0)], [tuple(range(7))], ms[i % 3]), r.uniform(-1, 1), r.uniform(0, 6), r.uniform(.6, 1.2) * (1.2 - .25 * (i % 3)), i % 3) for i in range(12)]; light("POINT", (x, y - .6, z + 1), 260 * s, "#ff8a3a", .5)
    def mv(t):
        for o, a, p, q, k in D: o.location = (x + a * s, y - .05 * k, z); o.scale = (s * q, 1, s * q * (1 + .22 * SN(t * 9 + p) + .12 * SN(t * 15 + p * 2))); o.rotation_euler = (0, .12 * SN(t * 7 + p), 0)
    VW.wm(mv)
def front(s, y, w, n, i, wd):  # a smashed or boarded shop window, a scorched wall
    P = E("tnfr", (TC + s * W2, y, KH)); P.rotation_euler = (0, 0, rad(-90 * s)); q = -1 if n % 2 else 1; ww = w - 1.5 - 2.5 - .4; wx = -q * (w / 2 - .7 - ww / 2); dx = q * (w / 2 - .7 - 1.25); r = random.Random(i); dk = sol("tnhole", "#14151a", .5, var=.1)
    if i % 3: box((wx, -.40, 3.45), (ww, .03, 3.9), dk, bevel=0, parent=P)
    if i % 3 == 1: [(lambda o: setattr(o, "rotation_euler", (0, rad(r.uniform(-9, 9)), 0)))(box((wx, -.56 - .03 * j, 2.0 + j * .86), (ww + .5, .09, .62), wd, bevel=.02, parent=P)) for j in range(4)]; (lambda o: setattr(o, "rotation_euler", (0, rad(32), 0)))(box((dx, -.66, 3.0), (3.0, .09, .5), wd, bevel=.02, parent=P)); (lambda o: setattr(o, "rotation_euler", (0, rad(-32), 0)))(box((dx, -.72, 3.0), (3.0, .09, .5), wd, bevel=.02, parent=P))
    if i % 3 == 2:
        g = BW.sold_new.glass("tnsh", (.8, .92, .95), .7)
        for k in range(15): a = r.choice((0, 1, 2, 3)); u = r.uniform(-.5, .5); L_ = r.uniform(.5, 1.5); b = (wx + u * ww, 1.5) if a == 0 else (wx + u * ww, 5.4) if a == 1 else (wx - ww / 2, 3.45 + u * 3.8) if a == 2 else (wx + ww / 2, 3.45 + u * 3.8); d = ((0, 1), (0, -1), (1, 0), (-1, 0))[a]; h = r.uniform(.25, .5); mesh([(b[0] - h * d[1], -.44, b[1] - h * d[0]), (b[0] + h * d[1], -.44, b[1] + h * d[0]), (b[0] + d[0] * L_ + r.uniform(-.3, .3), -.44, b[1] + d[1] * L_)], [(0, 1, 2)], g, parent=P)
        for k in range(24): x, yy, h = wx + r.uniform(-.6, .6) * ww, r.uniform(-2.4, -.7), r.uniform(.08, .26); a = r.uniform(0, 6); mesh([(x + h * C(a), yy + h * SN(a), .03), (x + h * C(a + 2), yy + h * SN(a + 2), .03), (x + h * C(a + 4), yy + h * SN(a + 4), .09)], [(0, 1, 2)], g, parent=P)
    for j in range(3):
        if (i + j) % 3 == 2: continue
        u = (j - 1) * (w / 3) if w >= 8.6 else (j - .5) * (w / 2)
        if abs(u) < w / 2 - .8: [(lambda o: setattr(o, "rotation_euler", (0, rad(g_), 0)))(box((u, -.42 - .08 * (g_ > 0), z_), (2.9, .09, .46), wd, bevel=.02, parent=P)) for z_ in (9.9, 14.2) for g_ in (28, -28) if z_ < 12 or i % 2]
    if i % 4 == 1: BW.picture("tngr%d" % (i % 8), graff(("HELP", "WHO IS THERE?", "STAY INSIDE", "DARK")[i // 4 % 4], i), 4.6, 1.6, P, (0, -.40, 8.6), .05)
def graff(w, i): im = Image.new("RGBA", (920, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.text((460, 160), w, font=fit("PermanentMarker", w, 860, 260), anchor="mm", fill=("#e8e2d2", "#d8382c")[i % 2]); return im
def vend():
    P = E("tnvm", (0, 0, 0)); P.rotation_euler = (0, 0, 0); rd = sol("bcvred", "#d8261c", .22, var=.03); box((0, 0, 3.1), (2.1, 2.9, 6.2), rd, bevel=.16, parent=P); im = Image.new("RGB", (600, 260), "#d8261c"); d = ImageDraw.Draw(im); f = ft("LilitaOne", 210); d.text((308, 140), "GLUG", font=f, anchor="mm", fill="#7a0c10"); d.text((300, 130), "GLUG", font=f, anchor="mm", fill="#fff6e0"); picture("bcvmt", im, 1.8, .9, P, (0, -1.47, 5.4), .7); B = bottles(); box((-.2, -1.34, 3.1), (1.4, .3, 3.3), sol("bcvdk", "#20161a", .3, var=.03), bevel=.05, parent=P); [bottle(B, i + j, (-.62 + .42 * i, -1.50, 1.6 + 1.06 * j), P, .58) for i in range(3) for j in range(3)]; return P
def banner(x, y, s):
    im = Image.new("RGB", (300, 760), "#d8261c"); d = ImageDraw.Draw(im); [d.polygon([(0, y0), (300, y0 - 150), (300, y0 - 75), (0, y0 + 75)], fill="#ef4a34") for y0 in range(0, 1000, 150)]; q = Image.new("RGBA", (700, 260), (0, 0, 0, 0)); qd = ImageDraw.Draw(q); f = ft("LilitaOne", 230); qd.text((356, 140), "GLUG", font=f, anchor="mm", fill="#7a0c10"); qd.text((348, 130), "GLUG", font=f, anchor="mm", fill="#fff6e0"); q = q.rotate(90, expand=True); im.paste(q, (20, 30), q); d.rectangle((0, 0, 299, 759), outline="#ffd23a", width=12); m = sol("bcgreen", "#17493f", .35, metal=.3, var=.06); picture("bcban", im, 1.15, 2.9, None, (x + s * .85, y - .02, 5.6), .1); [cyl((x + s * .1, y, z), (x + s * 1.5, y, z), .04, .04, m, 8) for z in (7.12, 4.10)]
VW.SETS["btown"] = build
VW.MOOD["tsun"] = dict(hor="#ffe6c0", top="#3595f2", amb=.98, sun=("#ffcf8a", 5.2, (.34, .72, -.60)), fog=("#ffe6c0", 50, 280, .58), key=("#fff0de", .55), rim=("#ffd08a", 2.0))
VW.MOOD["truin"] = dict(hor="#f4b47c", top="#56618c", amb=.80, sun=("#ffa466", 3.9, (.34, .72, -.52)), fog=("#dca07c", 28, 190, .72), key=("#ffe0c8", .55), rim=("#ff8a4a", 2.2))
VW.MOOD["tnew"] = dict(hor="#fff0d4", top="#3fa2f0", amb=1.02, sun=("#ffe0a8", 4.9, (.30, .70, -.64)), fog=("#ffe6c0", 50, 280, .55), key=("#fff0de", .55), rim=("#ffe0a8", 1.7)); VW.SETMOOD["btown"] = "tsun"
_b0 = VW.build_props
def props(): _b0(); states()
VW.build_props = props
_b1 = VW.build_props
def props2():  # a burst of water for the moment the car hits
    _b1(); F.CUR[0] = "burst"; m = sol("tnwat2", "#dff2fb", .08, var=.02); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.6, .85, 1, 1); b.inputs["Emission Strength"].default_value = .25; X["burst"] = [blob((0, 0, -80), .07 + .05 * (i % 3), m, 1, None, 0, 2) for i in range(110)]; F.CUR[0] = None
VW.build_props = props2
