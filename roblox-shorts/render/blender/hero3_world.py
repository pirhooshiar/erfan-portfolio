"""Ranked Villain, Part 3: what hero2_world.py does not have. The avatar-shop hair (hair_ugc.py) for everybody, and the props: g1 (one giant with joints: it walks, looks down, kneels), bigwall (the wall round the town, with a gate that opens from one side only),
mirror (a shadow with a number in it), sun3 (a sun that can go black), fire (purple flames), river (a bent stream of water), nbeam (the night, thrown), shards (window glass), splash (a hole of water in the wall)."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import hero2_world, hero_world as HW, hair_ugc, film as F, cast, powers, villain_world as VW
from film import M, box, cyl, blob, mesh, link, text, ez, back
X = VW.X; tau = 2 * math.pi
for w_ in ("dustin", "skye", "bmilo", "vmilo", "hmilo"):  # the edge of the body under the suit: the suit's own dark colour, never the old clothes
    if w_ in cast.CAST and w_ in ("dustin", "skye"): cast.CAST[w_] = dict(cast.CAST[w_], cloth=powers.PAL["warm" if w_ == "dustin" else "water"][1], cloth2=powers.PAL["warm" if w_ == "dustin" else "water"][1])
MI = ("#0a080c", "#1d191f", "#4a424c"); UGC = dict(bmilo=("messy", "#a24cff", MI), hmilo=("messy", None, MI), vmilo=("messy", None, MI), skye=("layers", "#3fa0ff", ("#0e0d18", "#1f1e30", "#403f60")), dustin=("wavy", None, ("#33211a", "#6a4a39", "#a98468")),
           kid2=("messy", None, ("#4a0f0c", "#a82a1c", "#e8603a")), curly=("wavy", None, ("#5a5f6c", "#a8aeba", "#eef0f6")), june=("layers", "#ffd23a", ("#120e10", "#2a2226", "#54464c")), finn=("wavy", None, ("#0f3a2a", "#1f8a5a", "#5ad08a")), junie=("layers", None, ("#12245a", "#2a55c0", "#6a98f0")),
           pedA=("messy", None, ("#3a1c0c", "#7a4220", "#b87840")), pedB=("layers", None, ("#5a3414", "#b0762c", "#ecc070")), pedC=("layers", None, ("#3a0f10", "#8a2a24", "#c85a44")), pedD=("wavy", None, MI), vmom=("layers", None, ("#2a140c", "#5a321c", "#8a5838")), tiny=("messy", None, ("#4a2a10", "#96602a", "#d89c50")), ben=("messy", None, ("#5a3414", "#b0762c", "#ecc070")))
_d1 = HW.dress  # (without the block hair of Part 2)
def dress(r):
    _d1(r)
    if r.who in UGC: st, tip, col = UGC[r.who]; hair_ugc.apply(r, st, tip, col)
    elif r.who in hero2_world.BLOCK: hero2_world.hair_block.blocky(r, hero2_world.BLOCK[r.who])
VW.dress = dress
VW.MOOD["eclipse"] = dict(VW.MOOD["hnight"], hor="#7a48d8", top="#1c1450", amb=.8, rim=("#c07aff", 1.8)); VW.MOOD["duel"] = dict(VW.MOOD["hnight"], hor="#8a5cf0", top="#2a2a90", rim=("#7fdcff", 1.4))
_p0 = VW.build_props
def build_props():
    _p0(); g = random.Random(12)
    def col(n): F.CUR[0] = n; e = F.empty(n, (0, 0, -90)); link(e); X[n] = e; return e
    SP, PV = HW.SPEC, HW.PIV; mt = dict(a=M("#5a4a94", rough=.5, var=.03), b=M("#40346e", rough=.5), c=M("#e0602a", rough=.5), d=M("#1c1428"), e=M("#b0a0d8")); ey = M("#ffd040", emit=4.0, fogon=False)
    for q in ("g1", "g2"):
        E = col(q); J = X[q + "j"] = {}
        for n, p in PV.items(): par = "body" if n in ("head", "aL", "aR") else None; e = F.empty(q + n, V(p) - (V(PV[par]) if par else V())); link(e); e.parent = J[par] if par else E; J[n] = e
        for n, bs in SP.items(): [box(tuple(V(c) - V(PV[n])), s, mt[m], parent=J[n], bevel=.16) for c, s, m in bs]
        for sx in (-1, 1): o = VW._sphere((sx * .98, -2.12, 1.65), (.66, .16, .66), ey, 24); link(o); o.parent = J["head"]
        o = VW._sphere((0, -2.35, 4.0), (.95, .2, .95), ey, 24); link(o); o.parent = J["body"]
    e = col("bigwall"); st = M("#4a3f86", kind="brick", var=.12); s2 = M("#6a5cb0", var=.06); dk = M("#2a2450", var=.05); gl = M("#a24cff", emit=2.6, fogon=False)
    for s in (-1, 1): box((s * 33.5, 0, 7), (60, 3, 14), st, parent=e, bevel=.05)
    box((0, 0, 11.6), (7.2, 3, 4.8), st, parent=e, bevel=.05); box((0, 0, 14.2), (127, 3.8, .7), s2, parent=e, bevel=.08); box((0, -1.62, 10.4), (127, .1, .22), gl, parent=e, bevel=0); [box((-61 + 3.6 * i, 0, 15.3), (1.9, 3.4, 1.8), st, parent=e, bevel=.06) for i in range(35)]
    for x in (-24, -10, 10, 24): box((x, 0, 9), (4.4, 4.6, 18), st, parent=e, bevel=.08); box((x, 0, 18.3), (5.2, 5.4, .8), s2, parent=e, bevel=.08); box((x, -2.36, 13), (1.0, .1, 2.6), gl, parent=e, bevel=.03)
    h = F.empty("gate", (-3.4, 0, 0)); link(h); h.parent = e; X["gate"] = h; box((3.4, 0, 4.5), (6.7, .7, 9), dk, parent=h, bevel=.05); [box((3.4, sy * .4, z), (6.7, .12, .5), s2, parent=h, bevel=.03) for z in (1.6, 4.6, 7.6) for sy in (-1, 1)]; box((5.7, -.62, 4.4), (.35, .5, 1.6), M("#ffd23a", emit=.5, metal=.4, rough=.3), parent=h, bevel=.06)
    e = col("splash"); wt = powers.soft("#6fd0ff", "#0e5fd8", .55, .9, .9); X["ring"] = [(powers._obj("rg", *powers._ico(.55), powers.soft("#c8f0ff", "#2a9cff", .7, .9, .95), e), k) for k in range(26)]; [link(o) for o, _ in X["ring"]]; d = VW._sphere((0, 0, 0), (2.6, .5, 4.2), wt, 32); link(d); d.parent = e
    e = col("mirror"); fr = M("#ffd23a", rough=.35, metal=.3, var=.04); box((0, .1, 5.0), (5.2, .4, 9.6), fr, parent=e, bevel=.2); box((0, -.12, 5.0), (4.4, .1, 8.8), M("#5a6ac8", emit=.35, rough=.15), parent=e, bevel=.06); [mesh([(x, -.19, z), (x + .5, -.19, z), (x + 1.9, -.19, z + 2.6), (x + 1.4, -.19, z + 2.6)], [(0, 1, 2, 3)], M("#a8b8ff", emit=.6), parent=e) for x, z in ((-2.0, 5.4), (-1.1, 5.4))]
    e = col("shade"); bk = M("#0c0818", rough=1.0); X["shadeo"] = [box(c, s, bk, parent=e, bevel=.1) for c, s in (((0, -.24, 3.9), (1.6, .06, 1.8)), ((-1.12, -.24, 3.9), (.62, .06, 1.8)), ((1.12, -.24, 3.9), (.62, .06, 1.8)), ((-.42, -.24, 2.1), (.74, .06, 1.9)), ((.42, -.24, 2.1), (.74, .06, 1.9)), ((0, -.24, 5.45), (1.1, .06, 1.1)))]
    mesh([(-.62, -.24, 5.6), (-.95, -.24, 6.0), (-.55, -.24, 6.05), (-.5, -.24, 6.45), (-.15, -.24, 6.2), (.15, -.24, 6.5), (.35, -.24, 6.15), (.8, -.24, 6.3), (.68, -.24, 5.9), (1.0, -.24, 5.7), (.6, -.24, 5.5)], [tuple(range(10, -1, -1))], bk, parent=e)
    for s in (-1, 1): o = VW._sphere((s * .24, -.32, 5.45), (.1, .05, .14), M("#c07aff", emit=5, fogon=False), 14); link(o); o.parent = e
    q = text("#1", (0, -.34, 7.5), 1.3, M("#ff3a3a", emit=2.2, fogon=False), ext=.02); q.parent = e
    e = col("sun3"); o = VW._sphere((0, 0, 0), (5, 1, 5), M("#ffe070", emit=5, fogon=False), 40); link(o); o.parent = e; X["halo"] = VW._sphere((0, .6, 0), (8, .6, 8), powers.soft("#fff6c0", "#ffc83a", 2.0, 1.6, .6), 40); link(X["halo"]); X["halo"].parent = e; X["dark3"] = VW._sphere((0, -1.6, 0), (5.1, .8, 5.1), M("#140c28", fogon=False), 40); link(X["dark3"]); X["dark3"].parent = e; X["corona"] = VW._sphere((0, .3, 0), (6.6, .5, 6.6), powers.soft("#f0d8ff", "#a24cff", 3.0, 1.4, .9), 40); link(X["corona"]); X["corona"].parent = e
    for nm, c1, c2, c3 in (("fire", "#f4e0ff", "#a24cff", "#5a1cc0"), ("ofire", "#fff6c0", "#ff9a2a", "#ff4a1a")):
        e = col(nm); L = X[nm + "o"] = []
        for k in range(15): m_ = powers.mat((c1, c2, c3)[k % 3], (2.4, 1.7, 1.2)[k % 3]); r_ = (.12, .2, .26)[k % 3]; o = powers._obj("fl", [(-r_, 0, 0), (0, -r_ * .5, .05), (r_, 0, 0), (0, r_ * .5, .05), (0, 0, 1.0), (-r_ * 1.1, 0, .32), (r_ * 1.1, 0, .32)], [(0, 1, 5), (1, 4, 5), (1, 2, 6), (1, 6, 4), (2, 3, 6), (3, 4, 6), (3, 0, 5), (3, 5, 4), (0, 3, 2, 1)], m_, e); link(o); L.append((o, k))
    for nm in ("fire2",):
        e = col(nm); L = X[nm + "o"] = []
        for k in range(15): m_ = powers.mat(("#f4e0ff", "#a24cff", "#5a1cc0")[k % 3], (2.4, 1.7, 1.2)[k % 3]); r_ = (.12, .2, .26)[k % 3]; o = powers._obj("fl", [(-r_, 0, 0), (0, -r_ * .5, .05), (r_, 0, 0), (0, r_ * .5, .05), (0, 0, 1.0), (-r_ * 1.1, 0, .32), (r_ * 1.1, 0, .32)], [(0, 1, 5), (1, 4, 5), (1, 2, 6), (1, 6, 4), (2, 3, 6), (3, 4, 6), (3, 0, 5), (3, 5, 4), (0, 3, 2, 1)], m_, e); link(o); L.append((o, k))
    e = col("hbig"); rd = M("#ff2a48", emit=.35, rough=.8, var=.03); ring = [(-x * 4.4, z * 4.4) for x, z in HW.HP] + [(a * 4.4, b * 4.4) for a, b in HW.ZZ]; m_ = len(ring); mesh([(x, y, z) for y in (-.05, .05) for x, z in ring], [tuple(range(m_)), tuple(range(2 * m_ - 1, m_ - 1, -1))] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)], rd, parent=e); q = text("Partners", (-1.02, -.09, .55), .46, M("#fff6f0", emit=.6), (90, 0, 0), ext=.005); q.parent = e
    for nm in ("eyeL", "eyeR"): e = col(nm); X[nm] = e; o = VW._sphere((0, 0, 0), (.062, .02, .092), powers.mat("#c060ff", 3.2), 20); link(o); o.parent = e; o = VW._sphere((0, -.015, 0), (.026, .012, .042), powers.mat("#ffffff", 3.0), 16); link(o); o.parent = e
    e = col("embers"); X["embo"] = [(powers._obj("em", *powers._ico(.07), powers.mat(("#ffb040", "#ff5a2a", "#d090ff")[k % 3], 4.0), e), g.uniform(-1, 1), g.uniform(0, 1), g.random()) for k in range(40)]; [link(o) for o, *_ in X["embo"]]
    wm_, wl = M("#2a8cf5", emit=.7, rough=.12, var=.03), powers.mat("#c8f2ff", 2.0); e = col("river"); X["riv"] = [(powers._obj("rv", *powers._ico(1.0), wm_ if k % 3 else wl, e), k) for k in range(54)]; [link(o) for o, _ in X["riv"]]
    e = col("nbeam"); a, b = powers.soft("#3a1470", "#0c0420", .5, 1.2, .95), powers.mat("#a24cff", 2.6); X["nbo"] = [(powers._obj("nb", *powers._ico(1.0), a if k % 4 else b, e), k) for k in range(54)]; [link(o) for o, _ in X["nbo"]]
    e = col("shards"); gm = M("#c8f0ff", emit=.9, rough=.1); X["sho"] = []
    for k in range(120): s_ = g.uniform(.2, .6); o = mesh([(-s_, 0, -s_ * .4), (s_ * .7, 0, -s_), (s_ * .2, 0, s_)], [(0, 1, 2)], gm, parent=e); X["sho"].append((o, (-1) ** k, g.uniform(-4, 40), g.uniform(3, 12), g.uniform(3, 9), g.uniform(-2, 4), g.uniform(4, 14)))
    F.CUR[0] = None
VW.build_props = build_props
def giant(x, y, rot, t=0, z=0, s=1, walk=None, kneel=0.0, which="g1", **p):  # joints in degrees, like rb(); kneel 0..1
    E = VW.use(which); q = dict(body=(0, 0, 0), head=(0, 0, 0), aL=(0, 0, 0), aR=(0, 0, 0), lL=(0, 0, 0), lR=(0, 0, 0))
    if walk: a = math.sin(t * walk * math.pi); q.update(lL=(-26 * a, 0, 0), lR=(26 * a, 0, 0), aL=(18 * a, 0, 0), aR=(-18 * a, 0, 0), body=(-3, 3 * a, 0)); z += .35 * abs(a)
    k = kneel; q.update(p)
    if k: q["lL"] = (-10 * k, 0, 0); q["lR"] = (74 * k, 0, 0); q["body"] = (13 * k + q["body"][0], 0, 0)
    J = X[which + "j"]; J["lL"].scale = (1, 1, 1 - .56 * k); J["lL"].location.y = -2.2 * k; E.location = (x, y, z - 3.6 * k * s); E.rotation_euler = (0, 0, math.radians(rot)); E.scale = (s,) * 3
    for n, a in q.items(): J[n].rotation_euler = [math.radians(v) for v in a]
    return E
def bigwall(x, y, up=1.0, gate=0.0, rot=0): VW.at(VW.use("bigwall"), (x, y, -19.5 * (1 - up)), (0, 0, rot)); X["gate"].rotation_euler = (0, 0, math.radians(-96 * gate))
def splash(p, t, s=1.0):
    VW.at(VW.use("splash"), p, (0, 0, 0), max(.001, s))
    for o, k in X["ring"]: a = k * tau / 26 + t * .8; w = 1 + .14 * math.sin(t * 9 + k * 2); o.location = (2.7 * w * math.cos(a), -.5, 4.3 * w * math.sin(a)); o.scale = (.8 + .4 * math.sin(t * 7 + k * 1.7),) * 3
def mirror(p, rot=0, shade=True, s=1.0, dx=0.0):
    VW.at(VW.use("mirror"), p, (0, 0, rot), s)
    if shade: a = math.radians(rot); VW.at(VW.use("shade"), (p[0] + dx * math.cos(a), p[1] + dx * math.sin(a), p[2]), (0, 0, rot), s)
def sun3(p, k, s=1.0, rot=0):  # k: 0 full sun .. 1 black
    VW.at(VW.use("sun3"), p, (0, 0, rot), s); X["dark3"].location.x = 11 * (1 - k); X["dark3"].scale = (5.1, .8, 5.1) if k > .02 else (.001,) * 3; X["halo"].scale = (8 * (1 - k) + .001, .6, 8 * (1 - k) + .001); X["corona"].scale = ((6.6 + .3 * math.sin(X["abs"] * 6)) * k + .001, .5, 6.6 * k + .001)
def fire(p, t, s=1.0, kind="fire", w=.35):
    VW.at(VW.use(kind), p, (0, 0, 0), max(.001, s))
    for o, k in X[kind + "o"]: f = .55 + .45 * math.sin(t * (9 + k % 5) + k * 2.1); a = k * 2.4; r_ = w * (k / 15) ** .5; o.location = (r_ * math.cos(a), r_ * math.sin(a) * .6 - .02 * (k % 3), 0); o.scale = (1, 1, (1.5 - 1.1 * r_ / max(w, .01) * .7) * (.6 + .6 * f)); o.rotation_euler = (0, .25 * math.sin(t * 7 + k), 0)
def embers(p, t, s=1.0):
    VW.at(VW.use("embers"), p, (0, 0, 0), s)
    for o, x, y, h in X["embo"]: f = (t * .7 + h) % 1; o.location = (x * (.3 + f) + .3 * math.sin(t * 3 + h * 20), y * .3, 3.4 * f); o.scale = ((1 - f) * 1.3 + .001,) * 3
def _stream(objs, a, b, t, r, head, arc):  # balls that run from a to b along an arc; head = how far it got (0..1)
    a, b = V(a), V(b); n = len(objs)
    for o, k in objs:
        f = (k / n + t * 1.6) % 1; on = f < head; p = a.lerp(b, f); p.z += arc * math.sin(math.pi * f); g_ = k * 2.4 + t * 5; q = r * (.35 + .5 * f); p += V((q * math.cos(g_) * .5, q * .4 * math.sin(g_ * 1.3), q * math.sin(g_) * .5)); o.location = p; o.scale = ((r * (.45 + .45 * f) * (1 + .2 * math.sin(k * 3 + t * 11))) if on else .001,) * 3
def river(a, b, t, r=1.0, head=1.0, arc=1.5): VW.at(VW.use("river"), (0, 0, 0)); _stream(X["riv"], a, b, t, r, head, arc)
def nbeam(a, b, t, r=1.0, head=1.0, arc=.6): VW.at(VW.use("nbeam"), (0, 0, 0)); _stream(X["nbo"], a, b, t, r, head, arc)
def shards(x, y, t):
    VW.at(VW.use("shards"), (x, y, 0))
    for o, s, dy, z, vx, vy, w in X["sho"]: u = max(0, t); o.location = (s * 9.6 - s * vx * u, dy + vy * u, max(.05, z + 3.0 * u - 9 * u * u)); o.rotation_euler = (w * u, w * .7 * u, 0); o.scale = (1.0 if t > 0 else .001,) * 3
for n, f in dict(giant=giant, bigwall=bigwall, splash=splash, mirror=mirror, sun3=sun3, fire=fire, embers=embers, river=river, nbeam=nbeam, shards=shards).items(): setattr(VW, n, f)
