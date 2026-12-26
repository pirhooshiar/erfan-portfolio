"""Ranked Villain, the hero story (Ep 1 of the Dec 26 version): what villain_world.py does not have. Import it before VW.film(): it adds two powers (light = Milo the hero, warm = Dustin's hands),
the hero Milo rig (hmilo), the robot, props (wave, beam, rain, bus, wall, remote, heart halves, the machine's glass, steam, grass) and one set, "vision": the red sky and the hundred giants."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import film as F, cast, powers, villain_world as VW
from film import M, box, cyl, blob, mesh, link, text, ez, back
X, R = VW.X, VW.R; VX = 1500.0; VW.VX = VX; tau = 2 * math.pi
# ---------------------------------------------------------------- the two new powers
powers.PAL["light"] = ("#f6f1e2", "#f2a51e", "#fff3b0", "#ffc93a", "#ffd24a"); powers.PAL["warm"] = ("#e8803a", "#7a3a22", "#ffe0a8", "#ff9a3a", "#ff8a3a"); powers.CAPE["light"] = 1
_sym0, _att0, _ani0 = powers._symbol, powers.attach, powers.animate
def _sym(d, kind, cx, cy, r, col, dark):
    if kind == "light":  # a sun: a disc and eight rays
        for k in range(8): a = k * tau / 8; q = lambda b, s: (cx + r * s * math.sin(b), cy - r * s * math.cos(b)); d.polygon([q(a - .2, .62), q(a, 1.18), q(a + .2, .62)], fill=col)
        d.ellipse((cx - r * .52, cy - r * .52, cx + r * .52, cy + r * .52), fill=col)
    elif kind == "warm":  # an open hand
        d.rounded_rectangle((cx - r * .5, cy - r * .1, cx + r * .5, cy + r * .9), int(r * .2), fill=col); [d.rounded_rectangle((cx + r * x, cy - r * h, cx + r * (x + .2), cy + r * .2), int(r * .09), fill=col) for x, h in ((-.5, .75), (-.23, .95), (.04, .95), (.31, .75))]; d.polygon([(cx + r * .4, cy + r * .5), (cx + r * .92, cy + r * .02), (cx + r * .78, cy - r * .14), (cx + r * .4, cy + r * .14)], fill=col)
    else: _sym0(d, kind, cx, cy, r, col, dark)
def _att(r, kind):
    b0 = set(bpy.data.objects); _att0(r, kind); r.pw["own"] = [o for o in bpy.data.objects if o not in b0 and o.type == "MESH"]
    if kind not in ("light", "warm"): return r
    before = set(bpy.data.objects); P = r.pw; m = powers.mat; P["orb"] = []; P["xs"] = []
    for sx, e in ((1, r.aL), (-1, r.aR)):
        h = powers._empty("hand", e, (sx * .04, 0, -1.95)); inner, outer = (("#fffbe0", "#ffd24a") if kind == "light" else ("#ffd08a", "#ff7a2a")); o = powers._soft(powers._obj("orb", *powers._ico(.4 if kind == "light" else .46, ), powers.soft(inner, outer, 2.2 if kind == "light" else 1.0, 1.6, .85), h)); P["orb"].append(o)
        if kind == "light": [P["xs"].append((powers._obj("ray", [(-.06, 0, .35), (.06, 0, .35), (0, 0, .85)], [(0, 1, 2)], m("#fff0a0", 4.0), h), q)) for q in range(7)]
        else: P["xs"] += [(powers._soft(powers._obj("steam", *powers._puff(.2, q, (.8, .8, 1.4)), powers.soft("#fff4e6", "#ffc890", .7, 1.6, .7), P["E"])), sx, q) for q in range(4)]
    if kind == "light": st = powers._ico(.13); P["sp"] = [powers._obj("spark", [v * (1.9 if i % 3 == 0 else .7) for i, v in enumerate(st[0])], st[1], m(("#fff6c0", "#ffd23a")[k % 2], 4.0), P["E"]) for k in range(16)]
    r.objs += [o for o in bpy.data.objects if o not in before]; _ani(r, 0.0); return r
def _ani(r, t, level=1.0, pop=9.0, cloak=False):
    _ani0(r, t, level, pop, cloak); P = getattr(r, "pw", None)
    if not P or "orb" not in P: 
        if P and P["kind"] != "smoke": P["E"].scale = (max(level, 0.0001),) * 3  # level 0 = the power is out
        if P and P["kind"] != "smoke" and "own" in P: [setattr(o, "hide_render", level < .01) for o in P["own"]]  # pieces that hang on the arms (bolts, flames) go out too
        return
    lv = max(level, .0001); w = 1 + .12 * math.sin(t * 7)
    if P["kind"] == "light":
        for o in P["orb"]: o.scale = (lv * w,) * 3
        for j, (o, q) in enumerate(P["xs"]): o.rotation_euler = (t * .9 + q * 1.7, q * tau / 7 + t * 1.6, 0); o.scale = (lv * (1 + .3 * math.sin(t * 5 + j)),) * 3
        for k, o in enumerate(P["sp"]): f = (t * .5 + k * .31) % 1; a = k * tau / 16 + t * 1.3; q = 1.9 + .3 * math.sin(t + k); o.location = (q * math.cos(a), q * math.sin(a), .3 + 3.4 * f); o.scale = (lv * 1.25 * math.sin(math.pi * f) ** .5 + .0001,) * 3; o.rotation_euler = (t * 2 + k, t * 3, 0)
    else:
        for o in P["orb"]: o.scale = (lv * w,) * 3
        for o, sx, q in P["xs"]: h = powers._fist(r, r.aL if sx > 0 else r.aR, sx); f = (t * .55 + q / 4 + .1 * sx) % 1; o.location = (h.x + sx * (.15 + .2 * math.sin(t * 2 + q * 2) * f), h.y - .15, h.z + .3 + 1.5 * f); o.scale = (lv * 1.2 * math.sin(math.pi * f) ** .7 + .0001,) * 3
powers._symbol, powers.attach, powers.animate = _sym, _att, _ani
cast.CAST["hmilo"] = dict(cast.CAST["vmilo"]); VW.SCALE["hmilo"] = VW.SCALE["vmilo"]; VW.KIT["hmilo"] = dict(hero="light"); VW.KIT["dustin"] = dict(hero="warm")
# ---------------------------------------------------------------- villain Milo (bmilo): the black suit of the dark rooftop, for every scene after the change
D_, D2_, P_, P2_ = (34, 31, 54), (62, 54, 98), (168, 84, 255), (226, 178, 255)
def armor(im, part, side):  # flat black plates with glowing seams (the same drawing as in dark_milo.py)
    from PIL import ImageDraw
    w, h = im.size; d = ImageDraw.Draw(im); d.rectangle((0, 0, w, h), fill=D_)
    if part == "torso":
        d.polygon([(0, 0), (w, 0), (w, .3 * h), (.5 * w, .48 * h), (0, .3 * h)], fill=D2_); d.rectangle((0, .8 * h, w, .9 * h), fill=(14, 13, 22))
        if side == "f":
            for m in (-1, 1): d.line([(.5 * w, .48 * h), (.5 * w + m * .5 * w, .3 * h)], fill=P_, width=int(.022 * w))
            d.polygon([(.5 * w, .34 * h), (.6 * w, .48 * h), (.5 * w, .64 * h), (.4 * w, .48 * h)], fill=P_); d.polygon([(.5 * w, .4 * h), (.55 * w, .48 * h), (.5 * w, .57 * h), (.45 * w, .48 * h)], fill=P2_); d.rectangle((.42 * w, .79 * h, .58 * w, .91 * h), fill=P_)
    elif part == "arm": d.rectangle((0, 0, w, .2 * h), fill=D2_); d.rectangle((0, .56 * h, w, h), fill=(14, 13, 22)); d.rectangle((0, .54 * h, w, .585 * h), fill=P_)
    else: d.rectangle((0, .55 * h, w, h), fill=(14, 13, 22)); d.rectangle((0, .53 * h, w, .575 * h), fill=P_)
    return im
armor.__name__ = "darkmilo"
cast.CAST["bmilo"] = dict(cast.CAST["vmilo"], cloth="#18162a", cloth2="#120f20", legs="#141220", glow="#a854ff", glow2="#e2b2ff", hair=tuple(cast.CAST["vmilo"]["hair"][:3]) + ("#a24cff",)); cast.CAST["bmilo"].pop("lace", None)
VW.SCALE["bmilo"] = VW.SCALE["vmilo"]; VW.KIT["bmilo"] = dict(VW.KIT["vmilo"], optcape=("#2a1250", .14, 3.1, 1.1)); _dress0 = VW.dress
def dress(r):
    _dress0(r)
    if r.who != "bmilo": return
    VW.repaint(r, armor, "darkmilo"); black = cast.mat("plate", "#3a3364", rough=.3, metal=.25, glow=.08); vio = powers.mat("#a24cff", 4.0)
    for o in r.objs:
        if o.type == "MESH" and o.name.split(".")[0] in ("arm", "torso", "hood"):
            for i in range(4 if o.name[0] != "h" else 0, len(o.material_slots)): o.material_slots[i].material = black
    for sx, e in ((1, r.aL), (-1, r.aR)):
        for dx, dz, s, m, bv in ((1.62, 4.02, (1.4, 1.34, .34), black, .08), (1.78, 4.3, (1.0, 1.0, .24), black, .08), (1.62, 3.83, (1.43, 1.37, .05), vio, .01)): r.objs.append(cast.hang(cast.limbbox((sx * dx, 0, dz), s, m, bevel=bv), e, (sx * 1.5, 0, 3.8)))
        sp = cast.obj("spike", [(sx * 1.5, -.3, 4.4), (sx * 2.1, -.3, 4.4), (sx * 2.1, .3, 4.4), (sx * 1.5, .3, 4.4), (sx * 2.35, 0, 5.15)], [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [black]); r.objs.append(cast.hang(sp, e, (sx * 1.5, 0, 3.8)))
VW.dress = dress
# ---------------------------------------------------------------- moods
VW.MOOD["hnight"] = dict(hor="#7f86f0", top="#2c3aa8", amb=1.0, sun=("#cfd8ff", 2.4, (.35, .5, -.79)), fog=("#6f78e0", 80, 380, .3), key=("#e6ecff", .95), rim=("#ffb060", 1.0), win="#3a50b0")
VW.MOOD["hall_n"] = dict(hor="#6a78e0", top="#3040a8", amb=.95, sun=("#c0ccff", 1.9, (.28, .55, -.79)), fog=("#5a68c8", 90, 420, .1), key=("#e2f4ff", 1.0), rim=("#5ad8ff", 1.0))
VW.MOOD["vision"] = dict(hor="#ff6a2e", top="#7a1030", amb=1.0, sun=("#ffb080", 2.4, (.2, -.6, -.6)), fog=("#ff5a30", 50, 300, .72), key=("#ffd8c0", 1.0), rim=("#ff4a2a", 1.8))
VW.SETMOOD["vision"] = "vision"
# ---------------------------------------------------------------- the robot (our own: a round-eyed tin giant, 16 tall, faces -y)
RC = dict(a="#4d66c4", b="#34468f", c="#ff8a2a", d="#20263f", e="#dfe6f6")
SPEC = dict(
    body=[((0, 0, 9.4), (6.4, 4.2, 5.6), "a"), ((0, -2.15, 9.9), (4.2, .3, 3.2), "e"), ((0, 0, 6.3), (4.6, 3.4, 1.0), "d"), ((0, 0, 12.5), (3.0, 2.4, .8), "d"), ((-3.9, 0, 11.6), (2.0, 3.0, 2.0), "c"), ((3.9, 0, 11.6), (2.0, 3.0, 2.0), "c"), ((0, -2.2, 7.5), (5.0, .3, .5), "c")],
    head=[((0, -.1, 14.4), (4.6, 3.6, 3.2), "a"), ((0, -1.95, 14.4), (4.0, .3, 2.2), "d"), ((0, 0, 16.15), (3.2, 2.6, .5), "c"), ((2.55, 0, 14.4), (.6, 1.4, 1.4), "c"), ((-2.55, 0, 14.4), (.6, 1.4, 1.4), "c"), ((0, -1.98, 13.1), (2.2, .3, .3), "e")],
    aL=[((4.3, 0, 9.4), (1.6, 1.8, 3.0), "b"), ((4.3, 0, 7.6), (1.2, 1.2, 1.0), "d"), ((4.3, 0, 6.0), (2.3, 2.4, 2.8), "a"), ((4.3, -.5, 4.3), (.7, 1.6, 1.0), "c"), ((4.9, .5, 4.3), (.7, .8, 1.0), "c")],
    aR=[((-4.3, 0, 9.4), (1.6, 1.8, 3.0), "b"), ((-4.3, 0, 7.6), (1.2, 1.2, 1.0), "d"), ((-4.3, 0, 6.0), (2.5, 2.6, 2.8), "a"), ((-4.3, 0, 4.4), (2.9, 3.0, .6), "c"), ((-4.3, 0, 4.05), (1.9, 2.0, .3), "d")],
    lL=[((1.7, 0, 4.9), (1.5, 1.6, 2.2), "d"), ((1.7, 0, 2.7), (2.3, 2.6, 2.8), "a"), ((1.7, -.4, .6), (2.7, 3.8, 1.2), "c")], lR=[((-1.7, 0, 4.9), (1.5, 1.6, 2.2), "d"), ((-1.7, 0, 2.7), (2.3, 2.6, 2.8), "a"), ((-1.7, -.4, .6), (2.7, 3.8, 1.2), "c")])
PIV = dict(body=(0, 0, 6), head=(0, 0, 12.8), aL=(4.0, 0, 11.4), aR=(-4.0, 0, 11.4), lL=(1.7, 0, 6), lR=(-1.7, 0, 6))
def build_robot():
    F.CUR[0] = "robot"; E = F.empty("robot", (0, 0, -90)); link(E); X["robot"] = E; J = X["rj"] = {}; mt = {k: M(c, rough=.45, metal=.15, var=.04) for k, c in RC.items()}
    for n, p in PIV.items(): par = "body" if n in ("head", "aL", "aR") else None; e = F.empty("rj_" + n, V(p) - (V(PIV[par]) if par else V())); link(e); e.parent = J[par] if par else E; J[n] = e
    for n, bs in SPEC.items(): [box(tuple(V(c) - V(PIV[n])), s, mt[m], parent=J[n], bevel=.16) for c, s, m in bs]
    X["reye"] = []
    for sx in (-1, 1): o = VW._sphere((sx * .98, -2.12, 1.65), (.66, .16, .66), M("#ffb020", emit=3.0, fogon=False), 24); link(o); o.parent = J["head"]; X["reye"].append(o)
    X["rcore"] = VW._sphere((0, -2.35, 4.0), (.95, .2, .95), M("#ffb020", emit=2.6, fogon=False), 24); link(X["rcore"]); X["rcore"].parent = J["body"]; X["rgun"] = VW._sphere((-.3, 0, -7.7), (1, 1, 1), M("#ff9a2a", emit=4.0, fogon=False), 20); link(X["rgun"]); X["rgun"].parent = J["aR"]
    X["reyem"] = dict(on=M("#ffb020", emit=3.0, fogon=False), off=M("#2c3350", rough=.4), red=M("#ff3a20", emit=3.4, fogon=False)); cyl((0, 0, 3.4), (0, 0, 4.9), .1, .07, mt["d"], 8, J["head"]); b = VW._sphere((0, 0, 5.0), (.3, .3, .3), X["reyem"]["red"]); link(b); b.parent = J["head"]
def rb(x, y, rot, t=0, z=0, walk=None, eyes="on", gun=0.0, tilt=0, s=1, **p):  # place the robot; joints in degrees: body, head, aL, aR, lL, lR = (x, y, z); walk = steps a second
    E = VW.use("robot"); q = dict(body=(0, 0, 0), head=(0, 0, 0), aL=(0, 0, 0), aR=(0, 0, 0), lL=(0, 0, 0), lR=(0, 0, 0))
    if walk: a = math.sin(t * walk * math.pi); q.update(lL=(-26 * a, 0, 0), lR=(26 * a, 0, 0), aL=(18 * a, 0, 0), aR=(-18 * a, 0, 0), body=(-3, 3 * a, 0), head=(0, -2 * a, 0)); z += .35 * abs(a)
    q.update(p); E.location = (x, y, z); E.rotation_euler = (math.radians(tilt), 0, math.radians(rot)); E.rotation_mode = "XYZ"; E.scale = (s,) * 3
    for n, a in q.items(): X["rj"][n].rotation_euler = [math.radians(v) for v in a]
    m = X["reyem"][eyes]; [o.data.materials.__setitem__(0, m) for o in X["reye"] + [X["rcore"]]]; X["rgun"].scale = (max(gun, .001),) * 3; return E
def _boxmesh(name, bs, piv, mt, s=1):  # many boxes in one mesh (for the hundred giants)
    vs, fs, mi = [], [], []; ks = list(mt)
    for c, z, m in bs:
        b = len(vs); c = V(c) - V(piv); vs += [(c.x + a * z[0] / 2, c.y + d * z[1] / 2, c.z + e * z[2] / 2) for a in (-1, 1) for d in (-1, 1) for e in (-1, 1)]; fs += [tuple(b + i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]; mi += [ks.index(m)] * 6
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); [me.materials.append(mt[k]) for k in ks]; me.polygons.foreach_set("material_index", mi); me.update(); return me
def build_vision():
    F.CUR[0] = "vision"; g = random.Random(4); VW.quad(VX - 260, -120, VX + 260, 320, M("#7a3040", var=.12, scale=.4), -.02); box((VX, 60, .0), (10, 360, .05), M("#4a2238", var=.1), bevel=0); [box((VX, -60 + 8 * i, .04), (.3, 3.6, .02), M("#ffb070", emit=.4), bevel=0) for i in range(40)]
    wn = M("#ffc060", emit=1.8, fogon=False)
    for s in (-1, 1):
        for i in range(9):  # the empty town on both sides of the road
            w, h = g.uniform(8, 11), g.uniform(7, 15); x = VX + s * (15 + g.uniform(0, 3)); y = -34 + i * 10.5; c = M(("#5a2848", "#6a3040", "#4a2450")[i % 3], var=.06); box((x, y, h / 2), (w, 8.6, h), c, bevel=0); box((x, y, h + .2), (w + .6, 9.2, .5), M("#8a4048"), bevel=0)
            [box((x - s * (w / 2 + .03), y - 2.6 + 2.6 * k, z), (.06, 1.3, 1.5), wn if g.random() < .45 else M("#35183a"), bevel=0) for k in range(3) for z in [2.6 + 3.2 * q for q in range(int((h - 1) / 3.2))]]
    mt = dict(a=M("#5a4a94", rough=.5, var=.03), b=M("#40346e", rough=.5), c=M("#e0602a", rough=.5), d=M("#1c1428"), e=M("#b0a0d8"), y=M("#ffd040", emit=4.0, fogon=False))
    eyes = [((sx * .98, -2.15, 14.4), (1.2, .1, 1.2), "y") for sx in (-1, 1)] + [((0, -2.35, 9.9), (1.6, .1, 1.6), "y")]; top = _boxmesh("gtop", SPEC["body"] + SPEC["head"] + SPEC["aL"] + SPEC["aR"] + eyes, (0, 0, 0), mt); ls = [_boxmesh("g" + n, SPEC[n], PIV[n], mt) for n in ("lL", "lR")]; X["giants"] = []
    for r_ in range(5):
        for i in range(20):
            x = VX + (i - 9.5) * 13 + (6.5 if r_ % 2 else 0); y = 74 + r_ * 22; e = bpy.data.objects.new("giant", top); bpy.context.scene.collection.objects.link(e); link(e); e.location = (x, y, 0); L = []
            for n, me in zip(("lL", "lR"), ls): o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); link(o); o.parent = e; o.location = PIV[n]; L.append(o)
            X["giants"].append((e, L, x, y, .12 * ((i * 7 + r_ * 3) % 5)))
    em = [M(c, emit=4.0, fogon=False) for c in ("#ffb040", "#ff6a2a")]; EM = []
    for k in range(70): o = mesh([(-.06, 0, 0), (0, 0, -.09), (.06, 0, 0), (0, 0, .09)], [(0, 1, 2, 3)], em[k % 2]); EM.append((o, VX + g.uniform(-14, 14), g.uniform(-22, 40), g.uniform(0, 14), g.uniform(.8, 2.0)))
    VW.wm(lambda t: [setattr(o, "location", (x + .8 * math.sin(t + z), y, (z + v * t) % 14)) for o, x, y, z, v in EM])
    [blob((VX + g.uniform(-230, 230), 300, g.uniform(50, 130)), (g.uniform(30, 60), 4, g.uniform(3, 7)), M(("#a81e38", "#ff7a3a")[k % 2], emit=.6, fogon=False), k, None, .1, 2) for k in range(14)]
    bl = M("#ffd23a", emit=3.0, fogon=False)
VW.SETS["vision"] = build_vision
def march(t, stop=None, y0=0.0):  # the giants walk (t = the vision's clock) until `stop`; then every leg comes down and every head... stays
    u = t if stop is None else min(t, stop); k = 1.0 if stop is None or t < stop else max(0, 1 - (t - stop) / .25)
    for e, L, x, y, ph in X["giants"]: a = math.sin((u * 1.25 + ph) * math.pi) * k; e.location = (x, y - 3.2 * u + y0, .4 * abs(a)); e.rotation_euler = (0, math.radians(2.5 * a), 0); L[0].rotation_euler = (math.radians(-24 * a), 0, 0); L[1].rotation_euler = (math.radians(24 * a), 0, 0)
# ---------------------------------------------------------------- props
HP = [(math.sin(a) ** 3 * .5, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 32) for a in [math.pi * i / 20 for i in range(21)]]; ZZ = [(-.07, -.36), (.08, -.2), (-.08, -.03), (.06, .08)]
_props0 = VW.build_props
def build_props():
    _props0(); build_robot(); g = random.Random(8)
    def col(n): F.CUR[0] = n; e = F.empty(n, (0, 0, -60)); link(e); X[n] = e; return e
    e = col("wave"); wt = M("#2a8cf5", emit=.55, rough=.12, var=.03); wl = M("#7fdcff", emit=.9, rough=.12); fo = M("#f4fcff", emit=1.0); N = 18; pr = [(0, 0), (.5, 1.4), (.7, 3.0), (.4, 4.6), (-.6, 5.8), (-2.0, 6.2), (-3.0, 5.5), (-3.2, 4.7), (-2.4, 5.2), (-1.5, 5.0), (-1.1, 3.8), (-1.6, 2.2), (-3.0, 0)]  # the wave runs toward -y: a curling lip
    vs = [(-9 + 18 * i / N, y * (1 + .06 * math.sin(i * 1.7)), z * (.55 + .45 * math.sin(math.pi * min(1, max(0, (i + 1.5) / (N + 3)))) ** .5) * (1 + .05 * math.sin(i * 2.3))) for i in range(N + 1) for y, z in pr]; K = len(pr); mesh(vs, [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(N) for j in range(K)] + [tuple(range(K)), tuple(N * K + j for j in reversed(range(K)))], wt, smooth=True, parent=e)
    X["foam"] = [(blob((0, 0, 0), .55 + .3 * (k % 3), fo if k % 3 else wl, k, e, .2, 2), k) for k in range(26)]
    e = col("beam"); b = powers.mat("#ffd24a", 2.4, .5, .45); c = powers.mat("#fffbe6", 7.0); X["beamo"] = [cyl((0, 0, 0), (0, 1, 0), 1.0, 1.0, b, 20, e), cyl((0, 0, 0), (0, 1, 0), .55, .55, c, 16, e)]
    e = col("ball"); link(e); o = VW._sphere((0, 0, 0), (1, 1, 1), powers.soft("#fffef0", "#ffc83a", 3.0, 1.4, .95), 24); link(o); o.parent = e  # a ball of light
    e = col("oball"); o = VW._sphere((0, 0, 0), (1, 1, 1), powers.soft("#fff0c0", "#ff6a1a", 3.0, 1.4, .95), 24); link(o); o.parent = e
    e = col("rain"); dm = powers.mat("#a8e4ff", 1.6); X["rdrop"] = [(powers._obj("rd", *powers._tear(.085, .42, .02), dm, e), g.uniform(-7, 7), g.uniform(-3.5, 6), g.random()) for k in range(150)]; [link(o) for o, *_ in X["rdrop"]]
    e = col("bus"); yb = M("#ffb81f", rough=.45, var=.04); dk = M("#22283c", rough=.4); gl = M("#a8e0ff", emit=.35, rough=.1); box((0, 0, 2.6), (3.4, 9.6, 3.6), yb, parent=e, bevel=.35); box((0, 0, 1.5), (3.5, 9.7, .35), dk, parent=e); [box((sx * 1.72, -3.3 + 1.65 * k, 3.3), (.08, 1.3, 1.3), gl, parent=e, bevel=.02) for sx in (-1, 1) for k in range(5)]; box((0, -4.82, 3.2), (2.8, .08, 1.6), gl, parent=e, bevel=.02); [cyl((sx * 1.45, y, .85), (sx * 1.85, y, .85), .85, .85, dk, 20, e) for sx in (-1, 1) for y in (-3, 3)]; [cyl((sx * 1.8, y, .85), (sx * 1.9, y, .85), .4, .4, M("#dfe6f2"), 14, e) for sx in (-1, 1) for y in (-3, 3)]; [VW._sphere((sx * 1.1, -4.86, 1.9), (.3, .1, .3), M("#fff6d0", emit=2.0)) for sx in ()]; [setattr(text("CITY BUS", (0, 0, 0), .62, M("#22283c"), (90, 0, 90 * sx)), "parent", e) or None for sx in ()]
    for sx in (-1, 1): q = text("CITY BUS", (sx * 1.77, 0, 2.1), .62, M("#22283c"), (90, 0, 90 * sx)); q.parent = e
    e = col("wall"); box((0, 0, 3.2), (6.4, 1.0, 6.4), M("#ffb52e", kind="brick", var=.1), parent=e); box((0, 0, 6.5), (6.8, 1.3, .3), M("#f4efe4"), parent=e)
    e = col("remote"); box((0, 0, 0), (.9, .34, 1.5), M("#2c3350", rough=.35), parent=e, bevel=.12); box((0, -.18, 0), (.72, .04, 1.3), M("#ff8a2a", rough=.4), parent=e, bevel=.08); cyl((0, -.18, .26), (0, -.34, .26), .27, .25, M("#ff2a2a", emit=1.6, fogon=False), 20, e); [cyl((x, -.18, z), (x, -.25, z), .09, .09, M("#dfe6f6"), 12, e) for x in (-.2, .2) for z in (-.2, -.46)]; cyl((.26, 0, .7), (.26, 0, 1.5), .04, .03, M("#dfe6f6", metal=.5, rough=.3), 8, e); o = VW._sphere((.26, 0, 1.55), (.09, .09, .09), M("#ff2a2a", emit=2.0, fogon=False), 12); link(o); o.parent = e
    for n, sx in (("hl", 1), ("hr", -1)):
        e = col(n); ring = [(sx * x, z) for x, z in HP] + ZZ; m_ = len(ring); mesh([(x, y, z) for y in (-.03, .03) for x, z in ring], [tuple(range(m_)), tuple(range(2 * m_ - 1, m_ - 1, -1))] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)], M("#ff2a48", emit=.35, rough=.8, var=.03), parent=e)
    e = col("glass"); nv = M("#2c3558", rough=.4); box((0, 0, 1.1), (1.0, .8, 2.2), nv, parent=e, bevel=.1); box((0, 0, 3.5), (2.7, .4, 2.7), nv, parent=e, bevel=.16); box((0, -.2, 3.5), (2.3, .08, 2.3), M("#5ae0ff", emit=1.5, fogon=False), parent=e, bevel=.08); X["palm"] = VW._sphere((0, -.3, 3.5), (1, .1, 1), powers.soft("#ffffff", "#9ff4ff", 3.0, 1.4, .95), 20); link(X["palm"]); X["palm"].parent = e
    e = col("steam"); sm = powers.soft("#fff8f0", "#ffd8b0", .6, 2.2, .5); X["steamo"] = [powers._soft(powers._obj("st", *powers._puff(.24, k, (.8, .8, 1.4)), sm, e)) for k in range(6)]; [link(o) for o in X["steamo"]]
    e = col("grass"); [mesh([(-.07, 0, 0), (.07, 0, 0), (g.uniform(-.25, .25), g.uniform(-.1, .1), g.uniform(.5, 1.1))], [(0, 1, 2)], M(("#5fd050", "#48b848", "#7fe060")[k % 3], emit=.12), loc=(g.uniform(-2.6, 2.6), g.uniform(-.8, 1.6), 0), parent=e) for k in range(150)]
    e = col("hallback"); W = M("#4f9cff", var=.04, scale=.3); TR = VW.TRIM(); box((0, -31, 16), (90, .6, 32), W, bevel=0, parent=e); box((0, -30.6, 2.2), (90, .3, 4.4), M("#7a4fe0", var=.05), bevel=0, parent=e); box((0, -30.5, 4.5), (90, .4, .3), TR, parent=e); box((0, -30.5, 4.4), (9, .5, 8.8), TR, parent=e); [box((sx * 2.1, -30.2, 4.1), (3.9, .4, 8.0), M("#c8392b", var=.06), parent=e) for sx in (-1, 1)]; [box((sx * .5, -29.9, 4.0), (.25, .3, 1.4), M("#e8b84a", metal=.5, rough=.3), parent=e) for sx in (-1, 1)]  # the far end of the hall (only the shots that look back need it)
    for x in (-26, -14, 14, 26): box((x, -30.6, 13), (6.4, .2, 11), M("#eef8ff", emit=1.1, fogon=False), bevel=0, parent=e); [box((x + q, -30.4, 13), (.24, .3, 11.2), TR, parent=e) for q in (-3.2, 0, 3.2)]; [box((x, -30.4, z), (6.6, .3, .24), TR, parent=e) for z in (7.4, 13, 18.6)]
    for x in (-20, -7, 7, 20): cyl((x, -30, 0), (x, -30, 28), .8, .7, TR, 16, e)
    e = col("nightcity"); mt = dict(a=M("#4a4fb8", var=.03), b=M("#5a48b0", var=.03), c=M("#3f5cc0", var=.03), r=M("#7f84e8"), y=M("#ffd070", emit=2.0, fogon=False), w=M("#8fe0ff", emit=1.6, fogon=False), k=M("#30358c"))  # a ring of towers with lit windows round the school lawn
    bs = []
    for ring, (rad, n, h0, h1) in enumerate(((78, 34, 9, 20), (100, 40, 18, 38))):
        for i in range(n):
            a = i * tau / n + ring * .08; x, y = rad * math.cos(a) * 1.15, rad * math.sin(a) - 8
            if y > 20: continue  # (behind the school)
            w = g.uniform(8, 13); h = g.uniform(h0, h1); ax = abs(math.cos(a)) > .7; bs.append(((x, y, h / 2), (w, w, h), "abc"[i % 3])); bs.append(((x, y, h + .3), (w + .8, w + .8, .7), "r"))
            if i % 4 == 0: bs += [((x, y, h + 2.5), (.35, .35, 4), "k"), ((x, y, h + 4.7), (.8, .8, .8), "y")]
            for q in range(int(w / 2)):
                for z in range(int((h - 2) / 2.6)):
                    if g.random() < .42: o_ = -w / 2 + 1.1 + q * 2; f = -1 if (x if ax else y) > 0 else 1; bs.append((((x + f * (w / 2 + .05)) if ax else x + o_, y + o_ if ax else y + f * (w / 2 + .05), 2 + z * 2.6), (.1, 1.1, 1.4) if ax else (1.1, .1, 1.4), "y" if g.random() < .75 else "w"))
    o = bpy.data.objects.new("ncity", _boxmesh("ncity", bs, (0, 0, 0), mt)); bpy.context.scene.collection.objects.link(o); link(o); o.parent = e
    sb = []
    for k in range(260): a = g.uniform(0, tau); q = g.uniform(.12, 1.1); s_ = g.choice((.5, .7, 1.1)); sb.append(((240 * math.cos(a) * math.cos(q), 240 * math.sin(a) * math.cos(q), 240 * math.sin(q)), (s_,) * 3, "s"))
    o = bpy.data.objects.new("stars", _boxmesh("stars", sb, (0, 0, 0), dict(s=M("#fff8e0", emit=3.0, fogon=False)))); bpy.context.scene.collection.objects.link(o); link(o); o.parent = e
    for p_, r_ in (((60, -215, 82), 19), ((215, -70, 80), 17)): o = VW._sphere(p_, (r_,) * 3, M("#fff2c8", emit=1.5, fogon=False), 32); link(o); o.parent = e
    F.CUR[0] = None
def nightcity(): VW.at(VW.use("nightcity"), (VW.SX, 0, 0))
VW.nightcity = nightcity; VW.build_props = build_props
def wave(x, y, t, rot=0, s=1.0, up=1.0):
    VW.at(VW.use("wave"), (x, y, 0), (0, 0, rot), (s, s, s * max(.02, up)))
    for o, k in X["foam"]: f = (t * 1.3 + k * .37) % 1; o.location = (-8.4 + 16.8 * ((k * .618) % 1), -2.6 - 1.6 * f + .4 * math.sin(k * 2.1), 5.2 - 4.6 * f * f + .5 * math.sin(k)); o.scale = (.4 + .9 * math.sin(math.pi * f),) * 3
def beam(a, b, r=1.0, t=0.0):  # a beam of light from a to b
    a, b = V(a), V(b); d = b - a; e = VW.use("beam"); e.location = a; e.rotation_mode = "QUATERNION"; e.rotation_quaternion = d.to_track_quat("Y", "Z"); w = r * (1 + .1 * math.sin(t * 17)); e.scale = (w, d.length, w)
def ball(p, r, kind="ball"): VW.at(VW.use(kind), p, (0, 0, 0), max(r, .001))
def rain(x, y, t, hang=None):  # drops round (x, y); hang = the time they all stop in the air
    VW.at(VW.use("rain"), (x, y, 0)); u = t if hang is None or t < hang else hang + (1 - math.exp(-(t - hang) * 7)) / 7
    for o, dx, dy, p in X["rdrop"]: z = 11 - 11 * ((u * 1.15 + p) % 1); o.location = (dx, dy, z + (.08 * math.sin(t * 3 + p * 30) if hang is not None and t > hang else 0))
def steam(p, t, s=1.0):
    VW.at(VW.use("steam"), p, (0, 0, 0), s)
    for k, o in enumerate(X["steamo"]): f = (t * .6 + k / 6) % 1; o.location = (.3 * math.sin(t * 2 + k * 2.2) * f + .16 * (k % 3 - 1), 0, 1.9 * f); o.scale = (1.5 * math.sin(math.pi * f) ** .7 + .001,) * 3
def heart(p, gap=0.0, rot=0.0, s=1.0, yaw=0, l=True, r=True):  # the paper heart: two halves, gap = how far apart
    for n, sx, on in (("hl", 1, l), ("hr", -1, r)):
        if on: a = math.radians(yaw); VW.at(VW.use(n), (p[0] + sx * gap * math.cos(a), p[1] + sx * gap * math.sin(a), p[2]), (0, sx * gap * 14 + rot, yaw), s)
for n, f in dict(rb=rb, march=march, wave=wave, beam=beam, ball=ball, rain=rain, steam=steam, heart=heart).items(): setattr(VW, n, f)
