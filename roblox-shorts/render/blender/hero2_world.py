"""Ranked Villain, Part 2: what hero_world.py does not have. Sets: "inhome" (living room + kitchen), "gone" (the empty red plain where the town was), "cal" (the countdown calendar).
Props: roof, tower (the clock tower, falls about its foot), lamps (street lamps that go out one by one), dstage (Dustin's stage), hposter (Milo's old hero poster), phone, hdoor (the hall's doors, open, warm light). kneelall(): the hundred giants kneel."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import quit_world, hero_world, hair_block, film as F, cast, powers, villain_world as VW  # (quit_world: the faces that talk)
from film import M, box, cyl, blob, mesh, link, text, ez, back
X, R = VW.X, VW.R; IX, GX, KX2 = 1800.0, 2100.0, 2400.0; VW.IX, VW.GX, VW.KX2 = IX, GX, KX2; tau = 2 * math.pi
# ---------------------------------------------------------------- half of the town wears block hair, half keeps the fluffy one
BLOCK = dict(curly="cut", finn="flat", pedA="spike", pedC="bob", cop1="flat", vdad="flat", ben="spike"); _dress0 = VW.dress
def dress(r):
    _dress0(r)
    if r.who in BLOCK: hair_block.blocky(r, BLOCK[r.who])
VW.dress = dress
# ---------------------------------------------------------------- moods
VW.MOOD["nroom"] = dict(hor="#5a68b8", top="#2c3880", amb=.95, sun=("#c8d2ff", 1.5, (.3, .5, -.81)), fog=("#4a58a8", 90, 400, .1), key=("#ffeed8", 1.05), rim=("#8a6cff", 1.2))
VW.MOOD["calm_red"] = dict(hor="#a02a4a", top="#3a1450", amb=1.0, sun=("#ffd0c0", 1.9, (.3, .55, -.78)), fog=("#6a1c40", 90, 400, .1), key=("#ffe8dc", 1.0), rim=("#ff5a3a", 1.4))
VW.SETMOOD.update(inhome="nroom", gone="vision", cal="calm_red")
def build_inhome():
    F.CUR[0] = "inhome"; T = VW.TRIM(); W = M("#6f8fe0", var=.04, scale=.3); W2 = M("#ffd98a", var=.04, scale=.3); WD = M("#a86f42", var=.1, kind="siding"); x = IX
    VW.quad(x - 16, -22, x + 1, 8, M("#c98a55", var=.1, scale=.6, kind="siding"), -.02); VW.quad(x + 1, -22, x + 18, 8, VW.checker("#f4ead2", "#7cc4e8", .5), -.02); box((x - 7.5, 8.3, 9), (17.4, .6, 18), W, bevel=0); box((x + 9.5, 8.3, 9), (17.4, .6, 18), W2, bevel=0); box((x + 1, 6.4, 9), (.6, 4.4, 18), T, bevel=0)
    box((x + .6, 7.9, .5), (36, .2, 1.0), T); [box((x + s, -6, 9), (.6, 30, 18), W if s < 0 else W2, bevel=0) for s in (-16, 18)]
    bpy.ops.mesh.primitive_cylinder_add(radius=5.2, depth=.06, vertices=44, location=(x - 6.6, -2.6, .03)); o = bpy.context.object; link(o); o.data.materials.append(M("#e8584a", var=.1, rough=.95)); bpy.ops.mesh.primitive_cylinder_add(radius=4.0, depth=.07, vertices=44, location=(x - 6.6, -2.6, .035)); o = bpy.context.object; link(o); o.data.materials.append(M("#ffe9b8", var=.06, rough=.95))
    # the couch on legs, with room under it for a cat
    C = M("#2fa08c", var=.06, rough=.9); [box((x - 6.8 + a, 4.0 + b, .6), (.3, .3, 1.2), WD) for a in (-3.4, 3.4) for b in (-1.2, 1.2)]; box((x - 6.8, 4.0, 1.65), (8.0, 3.2, .9), C, bevel=.25); box((x - 6.8, 5.4, 3.1), (8.0, .9, 2.8), C, bevel=.3); [box((x - 6.8 + s * 4.0, 4.0, 2.4), (.9, 3.4, 1.7), C, bevel=.3) for s in (-1, 1)]; [box((x - 6.8 + q, 4.6, 2.7), (1.6, .6, 1.5), M(c, var=.06), rot=0, bevel=.25) for q, c in ((-2.6, "#ffd23a"), (2.6, "#ff7a4a"))]
    for q, c in ((-9.6, "#ffd8a0"), (-6.8, "#a8e0ff"), (-4.0, "#ffc0a8")): box((x + q, 7.9, 8.4), (2.1, .16, 2.6), T); box((x + q, 7.8, 8.4), (1.7, .1, 2.2), M(c, emit=.3))
    for q, k in ((-9.6, 1), (-6.8, 3), (-4.0, 2)):  # the family pictures: little block people
        for i in range(k): u = x + q + (i - (k - 1) / 2) * .5; box((u, 7.72, 7.9), (.4, .06, .7), M(("#3d9be0", "#e8845a", "#5b8f6a")[i % 3])); box((u, 7.7, 8.5), (.34, .06, .34), M("#efc3a0")); box((u, 7.68, 8.7), (.38, .06, .14), M("#7a4a2a"))
    cyl((x - 12.8, 5.6, 0), (x - 12.8, 5.6, 5.4), .1, .1, M("#2a2d38"), 8); cyl((x - 12.8, 5.6, 5.2), (x - 12.8, 5.6, 6.7), 1.2, .7, M("#ffe2a0", emit=1.5, fogon=False), 18); VW.potplant(x - 14.2, 2.0, 1.2)
    # the kitchen: counter, stove, fridge, cupboards, a window with the night in it
    CT = M("#f4f6fa", var=.03); BL = M("#3f7fd0", var=.05); box((x + 8.4, 6.4, 1.6), (11.4, 2.6, 3.2), BL, bevel=.06); box((x + 8.4, 6.2, 3.35), (11.8, 3.0, .3), CT, bevel=.06); [box((x + 4.0 + 2.2 * i, 5.0, 1.7), (1.9, .1, 2.5), M("#5a9af0", var=.04), bevel=.05) for i in range(5)]; [box((x + 4.7 + 2.2 * i, 4.9, 2.2), (.14, .12, .6), M("#ffd23a")) for i in range(5)]
    [box((x + q, 6.9, 10.6), (3.0, 1.8, 3.2), BL, bevel=.08) for q in (3.6, 13.2)]; box((x + 15.8, 6.2, 3.9), (2.9, 2.8, 7.8), M("#ff6a4a", var=.04), bevel=.25); box((x + 14.7, 4.7, 4.4), (.16, .2, 2.2), T); [box((x + 15.8 + a, 4.74, b), (.6, .05, .7), M(c)) for a, b, c in ((-.2, 5.6, "#ffffff"), (.7, 6.2, "#ffe9a8"))]
    box((x + 8.4, 7.9, 8.6), (4.6, .12, 4.0), M("#26388a", emit=.8, fogon=False), bevel=0); [box((x + 8.4 + q * 2.3, 7.8, 8.6), (.24, .3, 4.3), T) for q in (-1, 0, 1)]; [box((x + 8.4, 7.8, 8.6 + q * 2.0), (4.9, .3, .24), T) for q in (-1, 0, 1)]; [box((x + 8.4 + a, 7.8, b), (.12, .05, .12), M("#fff6d0", emit=4, fogon=False)) for a, b in ((-1.6, 10.0), (-.9, 9.2), (1.2, 10.1), (1.8, 8.9), (.6, 7.6))]
    cyl((x + 5.4, 6.0, 3.5), (x + 5.4, 6.0, 4.3), .6, .6, M("#c8ccd4", rough=.3, metal=.6), 18); [blob((x + 10.6 + i * .5, 5.8, 3.85), .34, M(("#ff5a3a", "#8fd36a", "#ffb03a")[i]), i, None, .04, 2) for i in range(3)]
    cyl((x + 8.4, 2.0, 14), (x + 8.4, 2.0, 17), .05, .05, M("#2a2d38"), 6); cyl((x + 8.4, 2.0, 13.0), (x + 8.4, 2.0, 14.0), 1.3, .5, M("#ffe2a0", emit=1.6, fogon=False), 20); F.CUR[0] = None
def build_gone():
    F.CUR[0] = "gone"; g = random.Random(9); x0 = GX; VW.quad(x0 - 260, -140, x0 + 260, 320, M("#7a3040", var=.16, scale=.35), -.02); st = M("#5a2c4a", var=.12); s2 = M("#8a4450", var=.12)
    for i in range(26):  # stumps of walls: nothing is higher than his shoulder
        x = x0 + g.choice((-1, 1)) * g.uniform(5, 46); y = g.uniform(6, 90); h = g.uniform(.7, 3.2); w = g.uniform(3, 8); box((x, y, h / 2), (w, .8, h), (st, s2)[i % 2], rot=g.choice((0, math.pi / 2, .1)), bevel=.05); box((x + w * .4, y, h * .8), (1.2, .8, h * 1.6), (st, s2)[(i + 1) % 2], bevel=.05)
    for i in range(60): s_ = g.uniform(.3, 1.3); box((x0 + g.uniform(-34, 34), g.uniform(4, 70), s_ * .4), (s_, s_ * .8, s_ * .8), (st, s2)[i % 2], rot=g.uniform(0, 3), bevel=.04)
    D = M("#c8392b", var=.05); T = VW.TRIM(); box((x0 - 6.5, 16, 3.2), (3.0, .3, 6.2), D, bevel=.05); [box((x0 - 6.5 + s * 1.75, 16, 3.4), (.4, .6, 6.8), T) for s in (-1, 1)]; box((x0 - 6.5, 16, 6.8), (4.2, .6, .4), T)  # one front door still stands
    cyl((x0 + 7.2, 13, 0), (x0 + 7.6, 13, 6.2), .14, .12, M("#2a2438"), 8); sg = VW.sign("OUR TOWN", (x0 + 7.5, 12.8, 5.6), .62, 0, (4.4, 1.3), "#f4efe2", "#2a1a30"); 
    [blob((x0 + g.uniform(-230, 230), 300, g.uniform(50, 130)), (g.uniform(30, 60), 4, g.uniform(3, 7)), M(("#a81e38", "#ff7a3a")[k % 2], emit=.6, fogon=False), k, None, .1, 2) for k in range(14)]
    em = [M(c, emit=4.0, fogon=False) for c in ("#ffb040", "#ff6a2a")]; EM = []
    for k in range(70): o = mesh([(-.06, 0, 0), (0, 0, -.09), (.06, 0, 0), (0, 0, .09)], [(0, 1, 2, 3)], em[k % 2]); EM.append((o, x0 + g.uniform(-14, 14), g.uniform(-14, 40), g.uniform(0, 14), g.uniform(.8, 2.0)))
    VW.wm(lambda t: [setattr(o, "location", (x + .8 * math.sin(t + z), y, (z + v * t) % 14)) for o, x, y, z, v in EM])
    sm = M("#6a3a58", emit=.15, var=.05); SM = [(blob((0, 0, 0), 1.0, sm, k, None, .2, 2), x0 + (-30, -15, 14, 27, 4)[k % 5], 46 + 5 * (k % 3), k / 20) for k in range(20)]
    VW.wm(lambda t: [(setattr(o, "location", (x + 5 * ((t * .12 + p) % 1) ** 2, y, 1 + 22 * ((t * .12 + p) % 1))), setattr(o, "scale", (.8 + 3.4 * ((t * .12 + p) % 1),) * 3)) for o, x, y, p in SM]); F.CUR[0] = None
def build_cal():
    F.CUR[0] = "cal"; x = KX2; box((x, 6, 8), (60, .6, 40), M("#8a2444", var=.08, scale=.3), bevel=0); VW.quad(x - 30, -30, x + 30, 6, M("#4a1838", var=.1), -.02)
    [box((x + q * 3.2, 5.6, 8), (.5, .1, 40), M("#9c2c50", var=.05), bevel=0) for q in range(-8, 9)]; box((x, 5.2, 7.2), (8.6, .3, 10.6), M("#2a1020", rough=.5), bevel=.15); box((x, 5.0, 6.6), (7.8, .12, 8.8), M("#fff6e8", emit=.8, var=.02), bevel=.05); box((x, 4.96, 11.2), (7.8, .3, 1.9), M("#ff3a3a", emit=.8, var=.03), bevel=.08)
    [cyl((x + q * 1.9, 4.8, 11.9), (x + q * 1.9, 4.8, 12.9), .16, .16, M("#e4e6ea", metal=.6, rough=.3), 10) for q in (-1, 1)]; text("DAYS LEFT", (x, 4.78, 11.15), 1.15, M("#ffffff", emit=.8, fogon=False), ext=.03); X["calnum"] = text("90", (x, 4.88, 6.7), 5.6, M("#2a1020"), ext=.03)
    E = F.empty("calpage", (x, 4.7, 10.2)); link(E); X["calpage"] = E; box((0, 0, -3.8), (7.8, .06, 8.6), M("#fff6e8", emit=.8, var=.02), parent=E, bevel=.02); X["calold"] = text("91", (0, -.08, -3.5), 5.6, M("#2a1020"), ext=.02); X["calold"].parent = E; F.CUR[0] = None
VW.SETS.update(inhome=build_inhome, gone=build_gone, cal=build_cal)
def calendar(t, n, prev):  # the old page swings up and flies off; the new number is under it
    X["calnum"].data.body = str(n); X["calold"].data.body = str(prev); k = ez((t - .06) / .34); E = X["calpage"]; E.rotation_euler = (math.radians(-105 * k), 0, math.radians(14 * k)); E.location = (KX2 + 3 * k * k, 4.7 - 7 * k * k, 10.2 + 5 * k * k); E.scale = (1 if k < .99 else .001,) * 3
# ---------------------------------------------------------------- props
_props0 = VW.build_props; LAMPS = [(sx * 5.0, y) for y in (44, 37, 30, 23, 16, 9, 2) for sx in (-1, 1)]
def build_props():
    _props0(); g = random.Random(5)
    def col(n): F.CUR[0] = n; e = F.empty(n, (0, 0, -90)); link(e); X[n] = e; return e
    e = col("roof"); rf = M("#4a4a78", var=.08); pr = M("#7a78b0", var=.05); box((0, 3, -6), (17, 14, 12), M("#5a4a86", var=.06), parent=e, bevel=.05); box((0, 3, .02), (16.4, 13.4, .06), rf, parent=e, bevel=0); [box((sx * 8.3, 3, .55), (.6, 14.4, 1.1), pr, parent=e) for sx in (-1, 1)]; box((0, 9.8, .55), (17.2, .6, 1.1), pr, parent=e)
    box((5.6, 6.6, .9), (2.6, 2.2, 1.8), M("#c8ccd8", var=.04), parent=e, bevel=.12); cyl((5.6, 6.6, 1.8), (5.6, 6.6, 1.95), .8, .8, M("#2a2d38"), 18, e); cyl((-6.4, 7.6, 0), (-6.4, 7.6, 5.2), .09, .06, M("#2a2d38"), 8, e); [cyl((-6.4 - w, 7.6, z), (-6.4 + w, 7.6, z), .05, .05, M("#2a2d38"), 6, e) for w, z in ((1.2, 4.8), (.9, 4.2), (.6, 3.6))]; X["rlamp"] = VW._sphere((-6.4, 7.6, 5.4), (.2,) * 3, M("#ff3a2a", emit=4, fogon=False), 12); link(X["rlamp"]); X["rlamp"].parent = e
    e = col("tower"); br = M("#e0784a", kind="brick", var=.1); tr = M("#fff0d8", var=.04); box((0, 0, 1.0), (6.4, 6.4, 2.0), tr, parent=e, bevel=.1); box((0, 0, 9.5), (5.0, 5.0, 15.0), br, parent=e, bevel=.08); box((0, 0, 17.4), (5.8, 5.8, .7), tr, parent=e, bevel=.08); box((0, 0, 20.4), (5.2, 5.2, 5.4), br, parent=e, bevel=.08); box((0, 0, 23.3), (6.2, 6.2, .6), tr, parent=e, bevel=.08)
    mesh([(-3.1, -3.1, 23.6), (3.1, -3.1, 23.6), (3.1, 3.1, 23.6), (-3.1, 3.1, 23.6), (0, 0, 28.6)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], M("#3fa3c8", var=.06), parent=e); X["thand"] = []
    cyl((0, -2.66, 20.4), (0, -2.8, 20.4), 2.2, 2.2, M("#fffbe8", emit=.6), 32, e); [box((1.8 * math.sin(k * tau / 12), -2.84, 20.4 + 1.8 * math.cos(k * tau / 12)), (.2, .06, .2), M("#2a1a30"), parent=e, bevel=0) for k in range(12)]
    for ln, w in ((1.1, .22), (1.6, .14)): h = F.empty("thand", (0, -2.92, 20.4)); link(h); h.parent = e; box((0, 0, ln / 2), (w, .06, ln), M("#2a1a30"), parent=h, bevel=0); X["thand"].append(h)
    [box((0, -2.55, z), (1.1, .1, 2.0), M("#4a5aa0", emit=.1), parent=e, bevel=.04) for z in (7.4, 11.4, 15.0)]; box((0, -2.6, 3.8), (2.2, .16, 3.6), M("#7a4a2a"), parent=e, bevel=.05); box((0, -2.74, 4.3), (4.2, .12, 1.5), M("#ffd23a", emit=.5), parent=e, bevel=.05); q = text("CLOSED", (0, -2.84, 4.3), .92, M("#2a1a30")); q.parent = e
    e = col("rubble")  # the tower, down: a heap of brick blocks, the clock face leaning on it, the blue roof tipped over on top
    for i in range(30):
        q = i / 29; rr = 6.4 * (1 - q) ** .6; an = i * 2.4; w = g.uniform(1.5, 2.6); b = box((rr * math.cos(an) * 1.15, rr * math.sin(an) * .7, .7 + 4.6 * q ** 1.3), (w, w * .8, w * .7), br if i % 4 else tr, parent=e, bevel=.08); b.rotation_euler = (g.uniform(-.5, .5), g.uniform(-.5, .5), g.uniform(-1, 1))
    h = F.empty("rroof", (1.7, .3, 5.6)); link(h); h.parent = e; h.rotation_euler = (.25, .5, .3); mesh([(-3.1, -3.1, 0), (3.1, -3.1, 0), (3.1, 3.1, 0), (-3.1, 3.1, 0), (0, 0, 4.4)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], M("#3fa3c8", var=.06), parent=h); box((0, 0, -.3), (6.2, 6.2, .6), tr, parent=h, bevel=.08)
    h = F.empty("rclock", (-2.6, -4.3, 2.7)); link(h); h.parent = e; h.rotation_euler = (-.42, .3, -.12); cyl((0, .1, 0), (0, -.1, 0), 2.4, 2.4, M("#fffbe8", emit=.6), 32, h); [box((1.95 * math.sin(k * tau / 12), -.15, 1.95 * math.cos(k * tau / 12)), (.22, .06, .22), M("#2a1a30"), parent=h, bevel=0) for k in range(12)]
    for ln, an in ((1.2, 2.2), (1.7, -.6)): b = box((ln / 2 * math.sin(an), -.16, ln / 2 * math.cos(an)), (.18, .06, ln), M("#2a1a30"), parent=h, bevel=0); b.rotation_euler = (0, an, 0)
    X["lampo"] = []; e = col("lamps"); pm = M("#2a2d48", rough=.5); gm = M("#ffe6a0", emit=5, fogon=False); dm = M("#3a3f60"); pl = powers.mat("#ffdf90", 1.0, .16, .16)
    for x, y in LAMPS:
        s = -1 if x > 0 else 1; cyl((x, y, 0), (x, y, 8.4), .13, .1, pm, 8, e); cyl((x, y, 8.3), (x + s * 1.5, y, 8.7), .08, .07, pm, 8, e); box((x + s * 1.6, y, 8.6), (1.0, .6, .24), pm, parent=e, bevel=.05); d = VW._sphere((x + s * 1.6, y, 8.36), (.34, .26, .2), dm, 12); link(d); d.parent = e
        o = VW._sphere((x + s * 1.6, y, 8.32), (.4, .32, .28), gm, 12); link(o); o.parent = e; c = cyl((x + s * 1.6, y, .1), (x + s * 1.6, y, 8.2), 2.0, .25, pl, 20, e); c.visible_shadow = False; X["lampo"].append((o, c, x + s * 1.6, y))
    e = col("dstage"); box((0, 0, .7), (12.4, 7, 1.4), M("#b8743c", kind="siding", var=.08), parent=e, bevel=.06); box((0, -3.56, .7), (12.6, .14, 1.3), M("#ff8a2a", var=.05), parent=e); box((0, 3.2, 6.4), (12.6, .3, 10), M("#2f6fd0", var=.05), parent=e, bevel=.06); [cyl((sx * 6.3, 3.0, 0), (sx * 6.3, 3.0, 12.2), .24, .24, M("#ffd23a", rough=.4), 12, e) for sx in (-1, 1)]
    box((0, 2.96, 9.7), (11.6, .12, 2.3), M("#fff6e8", emit=.7), parent=e, bevel=.06); q = text("OUR NEW HERO", (0, 2.84, 9.7), 1.36, M("#ff6a1a")); q.parent = e; [mesh([(-.4, 0, 0), (.4, 0, 0), (0, 0, -1.0)], [(0, 1, 2)], M(("#ff5a3a", "#ffd23a", "#4ad08a", "#ffffff")[k % 4]), loc=(-5.8 + k * .97, 2.7, 12.0 - .6 * math.sin(math.pi * k / 12)), parent=e) for k in range(13)]
    [cyl((sx * 5.2, -2.9, 1.4), (sx * 5.2, -2.9, 1.7), .5, .5, M("#2a2d38"), 14, e) for sx in (-1, 1)]; [mesh([(1.1 * (1 if k % 2 == 0 else .45) * math.sin(k * math.pi / 5) + c, 2.8, 6.0 + 1.1 * (1 if k % 2 == 0 else .45) * math.cos(k * math.pi / 5)) for k in range(10)], [tuple(range(10))], M("#ffd23a", emit=.5), parent=e) for c in (-4.6, 4.6)]
    e = col("hposter"); box((0, .1, 0), (3.9, .12, 5.3), M("#ffd23a", var=.04), parent=e); box((0, .02, 0), (3.5, .08, 4.9), M("#4ab0ff", var=.04), parent=e, bevel=0)
    keep = cast.LOOK; cast.LOOK = {"trim": "#3a3648", **cast.CAST["vmilo"]}; f = cast.block_face("happy"); cast.LOOK = keep; box((0, -.02, -1.05), (1.9, .06, 1.1), M("#f6f1e2"), parent=e, bevel=.03); box((0, -.05, -.98), (.5, .05, .5), M("#f2a51e"), parent=e, bevel=.03)
    o = cast.obj("photo", [(-.85, -.045, -.5), (.85, -.045, -.5), (.85, -.045, 1.1), (-.85, -.045, 1.1)], [(0, 1, 2, 3)], [F.fogged(cast.mat("hphoto", img=f, rough=.8))], uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); link(o); o.parent = e
    mesh([(-1.0, -.07, .72), (-.95, -.07, 1.3), (-.5, -.07, 1.56), (0, -.07, 1.62), (.5, -.07, 1.58), (.96, -.07, 1.3), (1.0, -.07, .72), (.72, -.07, 1.0), (.3, -.07, .84), (-.2, -.07, 1.0), (-.66, -.07, .86)], [(0, 1, 10), (1, 2, 10), (2, 9, 10), (2, 3, 9), (3, 8, 9), (3, 4, 8), (4, 7, 8), (4, 5, 7), (5, 6, 7)], M(cast.CAST["vmilo"]["hair"][1], var=.05), parent=e); q = text("#1 HERO", (0, -.04, 2.0), .72, M("#ffffff", emit=.3)); q.parent = e; q = text("MILO", (0, -.04, -2.05), .72, M("#ffffff", emit=.3)); q.parent = e
    e = col("phone"); pm = M("#ff5a3a", rough=.35); box((0, 0, 0), (.24, .3, 1.15), pm, parent=e, bevel=.08); [box((-.14, 0, z), (.3, .34, .3), pm, parent=e, bevel=.08) for z in (-.45, .45)]
    e = col("hdoor"); box((0, 0, 4.1), (8.0, .1, 8.0), M("#ff9a3c", emit=1.15, fogon=False), parent=e, bevel=0); X["dleaf"] = []
    for sx in (-1, 1): h = F.empty("leaf", (sx * 4.05, .2, 0)); link(h); h.parent = e; box((-sx * 2.0, 0, 4.1), (3.95, .3, 8.0), M("#c8392b", var=.06), parent=h); box((-sx * 3.5, .24, 4.0), (.25, .3, 1.4), M("#e8b84a", metal=.5, rough=.3), parent=h); X["dleaf"].append((h, sx))
    X["gleam"] = mesh([(-4, .3, .05), (4, .3, .05), (9, 26, .05), (-9, 26, .05)], [(0, 1, 2, 3)], powers.mat("#ffa04a", 1.0, .3, .3), parent=e); F.CUR[0] = None
VW.build_props = build_props
def roof(x, y, z): VW.at(VW.use("roof"), (x, y, z)); X["rlamp"].scale = (.2 if (X["abs"] % 1.6) < .8 else .001,) * 3
def tower(x, y, tilt=0.0, z=0.0, side=0.0):  # tilt: degrees toward the camera (-y), it turns over the front edge of its foot
    a = math.radians(tilt); VW.at(VW.use("tower"), (x, y - 3.2 + 3.2 * math.cos(a), z + 3.2 * math.sin(a)), (tilt, side, 0)); w = X["abs"]; X["thand"][0].rotation_euler = (0, w * .5, 0); X["thand"][1].rotation_euler = (0, w * 6, 0)
def lamps(x, y, off=None, step=.1, hand=None):  # off = seconds since the first pair went dark; each light flies to `hand`
    VW.at(VW.use("lamps"), (x, y, 0)); fly = []
    for i, (o, c, lx, ly) in enumerate(X["lampo"]):
        u = -1 if off is None else off - (i // 2) * step; on = u < 0; c.scale = (1, 1, 1) if on else (.001,) * 3; c.hide_render = not on
        if on: o.location = (lx, ly, 8.32); o.scale = (.4, .32, .28)
        elif hand is not None and u < .5: k = ez(u / .5); p = V((lx, ly, 8.32)).lerp(V((hand[0] - x, hand[1] - y, hand[2])), k); p.z += 1.6 * math.sin(math.pi * k); o.location = p; o.scale = (.42 * (1 - .4 * k),) * 3
        else: o.scale = (.001,) * 3
def hdoor(k):  # k: 0 shut .. 1 open
    VW.at(VW.use("hdoor"), (0, -29.4, 0)); [setattr(h, "rotation_euler", (0, 0, math.radians(-sx * 100 * k))) for h, sx in X["dleaf"]]; X["gleam"].scale = (max(.01, k), max(.01, k), 1)
def kneelall(t, t0, y0=0.0, walked=7.16, wave_=.05):  # every giant goes down on one knee, the front row first; heads bow
    for e, L, x, y, ph in X["giants"]:
        k = ez((t - t0 - wave_ * (y - 74) / 22 - ph * .25) / .55); e.location = (x, y - 3.2 * walked + y0, -3.6 * k); e.rotation_euler = (math.radians(13 * k), 0, 0); L[0].rotation_euler = (math.radians(-10 * k), 0, 0); L[0].scale = (1, 1, 1 - .56 * k); L[0].location.y = -2.2 * k; L[1].rotation_euler = (math.radians(74 * k), 0, 0)
_march0 = VW.march
def march(*a, **k):
    for e, L, *_ in X["giants"]: e.rotation_euler = (0, 0, 0); L[0].scale = (1, 1, 1); L[0].location.y = 0
    _march0(*a, **k)
for n, f in dict(roof=roof, tower=tower, lamps=lamps, hdoor=hdoor, kneelall=kneelall, march=march, calendar=calendar).items(): setattr(VW, n, f)
