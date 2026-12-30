"""The Splinter: our arena story. The set "arena" (a round stone arena, a crowd that bounces, pines and hills outside), the props: wfist (a wooden fist as big as a tower), warm (a wooden arm that grabs), jack (the Lumberjack: an iron giant with a saw),
wood (the forest that stands up: one giant with many arms, pines on its shoulders). Look: between our clean toy look and a textured, dramatic one: bump on stone, sand and wood, low warm sun, soft haze; faces and clothes stay clean."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import hero2_world, hero_world as HW, hair_ugc, film as F, cast, powers, villain_world as VW
from film import M, box, cyl, blob, mesh, link, ez, back
X = VW.X; tau = 2 * math.pi; C, SN = math.cos, math.sin
cast.CAST.update(kip=dict(skin="#f1c9a8", hair=("#a87420", "#f0c040", "#fff0a0"), style="messy", cloth="#2f9a5c", cloth2="#25804a", glow="#fff2d0", glow2="#ffffff", legs="#6a4a30"),
                 rory=dict(skin="#f3cbb0", hair=("#7a2408", "#e0561c", "#ffa060"), style="messy", cloth="#4a3a8c", cloth2="#3c2f74", glow="#ff9a2e", glow2="#ffd23a", legs="#2a2440"))
UGC = dict(kip=("messy", None, ("#b87c1c", "#f6c83c", "#fff2a8")), rory=("wavy", None, ("#8a2a08", "#ea5c1c", "#ffa868")))
_d0 = VW.dress
def dress(r):
    _d0(r)
    if r.who in UGC: hair_ugc.apply(r, *UGC[r.who])
VW.dress = dress
VW.MOOD["arena"] = dict(hor="#ffd9a0", top="#2f78d8", amb=.62, sun=("#ffd498", 4.4, (.66, .42, -.55)), fog=("#ffdcae", 46, 300, .62), key=("#fff0dc", .75), rim=("#ffc878", 2.4))
VW.MOOD["doom"] = dict(hor="#ffa45e", top="#3a3f9c", amb=.6, sun=("#ffb070", 3.8, (.6, .55, -.5)), fog=("#e89a78", 60, 300, .6), key=("#fff0dc", .8), rim=("#ff9a4a", 2.0))
VW.SETMOOD["arena"] = "arena"
def rough(m, sc_=6.0, k=.35):  # relief on a flat material
    if m.get("rg"): return m
    m["rg"] = 1; t = m.node_tree; b = t.nodes["Principled BSDF"]; tc = t.nodes.new("ShaderNodeTexCoord"); n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc_; n.inputs["Detail"].default_value = 6; u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = k; u.inputs["Distance"].default_value = .12
    t.links.new(tc.outputs["Object"], n.inputs[0]); t.links.new(n.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"]); return m
def fire(r, sides="LR"):
    for q in sides: p = r.hand(q); at_ = VW.at(VW.use("fire" + q), p, (0, 0, 0), 1.0)
def ring(r0, r1, z0, z1, m, n=96):  # a solid ring
    vs = []; fs = []
    for i in range(n): a = tau * i / n; vs += [(r * C(a), r * SN(a), z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]
    for i in range(n): j = (i + 1) % n; fs += [(4 * i + q, 4 * j + q, 4 * j + (q + 1) % 4, 4 * i + (q + 1) % 4) for q in range(4)]
    return mesh(vs, [f[::-1] for f in fs], m)
def pine(x, y, z, s, mt, tr, parent=None): cyl((x, y, z), (x, y, z + 2 * s), .35 * s, .3 * s, tr, 6, parent); [cyl((x, y, z + (1.3 + 1.7 * k) * s), (x, y, z + (4.3 + 1.7 * k) * s), (2.3 - .55 * k) * s, .04, mt[k % len(mt)], 9, parent) for k in range(3)]
def pines(): return [rough(M(c, var=.2), 3, .8) for c in ("#2c7a4a", "#358a54", "#256a42")]
class Bag:  # many small boxes in one mesh
    def __init__(s): s.v = []; s.f = []
    def box(s, c, d, a=0):
        x, y, z = [q / 2 for q in d]; n = len(s.v); ca, sa = C(a), SN(a); s.v += [(c[0] + px * ca - py * sa, c[1] + px * sa + py * ca, c[2] + pz) for px, py, pz in ((-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z))]; s.f += [tuple(n + i for i in q) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    def done(s, m): return mesh(s.v, s.f, m) if s.v else None
def build_arena():
    F.CUR[0] = "arena"; g = random.Random(4); sand = rough(M("#e8c088", var=.12, scale=.35), 1.6, .5); st = rough(M("#cdb494", kind="brick", var=.1), 5, .5); s2 = rough(M("#b89a78", var=.1), 5, .5); s3 = rough(M("#dcc8a8", var=.08), 5, .4)
    mesh([(0, 0, 0)] + [(42 * C(tau * i / 64), 42 * SN(tau * i / 64), 0) for i in range(64)], [(0, i + 1, (i + 1) % 64 + 1) for i in range(64)], sand); gr = rough(M("#6cae4e", var=.18, scale=.05), 1, .6); mesh([(-500, -500, -.6), (500, -500, -.6), (500, 500, -.6), (-500, 500, -.6)], [(0, 1, 2, 3)], gr)
    [blob((30 * g.uniform(-1, 1), 30 * g.uniform(-1, 1), 0), (g.uniform(.15, .5),) * 3, s2, k, None, .3, 1) for k in range(46)]
    ring(38, 40.5, 0, 6, st); ring(37.8, 40.7, 6, 6.6, s3); [ring(40.5 + 1.9 * k, 42.4 + 1.9 * k, 0, 5.4 + 1.5 * k, s2, 72) for k in range(12)]; ring(63.3, 66.5, 0, 28, st); ring(63.0, 66.8, 28, 28.8, s3)
    mer = Bag(); [mer.box((65 * C(a), 65 * SN(a), 30.1), (3.2, 2.4, 2.7), a) for a in [tau * i / 72 for i in range(72)]]; mer.done(s3)
    shirts = ["#ff5a3c", "#3f8fff", "#ffd23a", "#38c878", "#b06aff", "#fff2dc", "#ff9a3a", "#22c0c0"]; skins = ["#f1c9a8", "#c98d62", "#8a5a3c"]; hairs = ["#2a1812", "#7a4220", "#e8b040", "#a83018", "#3a3a48"]
    bags = {(k, c): Bag() for k in range(4) for c in shirts + skins + hairs + ["#14121c"]}
    for k in range(12):
        r = 41.6 + 1.9 * k; z = 5.4 + 1.5 * k; n = int(tau * r / 1.75)
        for i in range(n):
            if g.random() < .06: continue
            a = tau * (i + g.uniform(-.15, .15)) / n; q = g.randrange(4); P = lambda ox, oy, oz: (r * C(a) + ox * C(a) - oy * SN(a), r * SN(a) + ox * SN(a) + oy * C(a), z + oz); s, h, hr = g.choice(shirts), g.choice(skins), g.choice(hairs)
            bags[q, s].box(P(0, 0, .95), (.6, .95, 1.2), a); bags[q, h].box(P(0, 0, 1.95), (.66, .7, .72), a); bags[q, hr].box(P(.08, 0, 2.38), (.74, .8, .3), a); bags[q, hr].box(P(.34, 0, 2.05), (.2, .8, .5), a); [bags[q, "#14121c"].box(P(-.34, sy * .17, 2.0), (.04, .1, .16), a) for sy in (-1, 1)]
            up = g.random() < .45; [bags[q, h if up else s].box(P(0, sy * .66, 1.9 if up else .95), (.36, .32, 1.3 if up else 1.1), a) for sy in (-1, 1)]
    crowd = [[o for (q, c), b in bags.items() if q == k for o in [b.done(M(c, var=.03))] if o] for k in range(4)]; VW.wm(lambda t: [setattr(o.location, "z", .5 * abs(math.sin(t * (5.2 + .5 * k) + k * 1.4))) for k, os_ in enumerate(crowd) for o in os_])
    for i in range(8):  # towers and flags
        a = tau * (i + .5) / 8; x, y = 66 * C(a), 66 * SN(a); cyl((x, y, 0), (x, y, 38), 5, 4.6, st, 20); cyl((x, y, 38), (x, y, 39.2), 5.4, 5.4, s3, 20); cyl((x, y, 39.2), (x, y, 49), 5.8, .1, rough(M(("#e0503a", "#3f7fe0")[i % 2], var=.1, kind="tiles"), 4, .4), 20); cyl((x, y, 48), (x, y, 55), .16, .12, s2, 6)
        VW.flag(mesh([(0, 0, 0), (5, 0, -.9), (0, 0, -2.6)], [(0, 1, 2)], M("#ffd23a"), loc=(x, y, 55)), 10, 3, i)
    for i in range(24): a = tau * i / 24; w = V((37.7 * C(a), 37.7 * SN(a), 0)); u = V((-SN(a), C(a), 0)); c = M(("#e0503a", "#ffc23a", "#3f7fe0")[i % 3], var=.05); mesh([w + u * -1 + V((0, 0, 5.6)), w + u + V((0, 0, 5.6)), w + u + V((0, 0, 1.6)), w + V((0, 0, .8)), w - u + V((0, 0, 1.6))], [(0, 1, 2, 3, 4)], c)
    pm, tr = pines(), M("#6a4428", kind="bark"); X["nearpines"] = []
    for i in range(150): a = g.uniform(0, tau); r = g.uniform(78, 170); pine(r * C(a), r * SN(a), -1, g.uniform(2.6, 5.2), pm, tr)
    for i in range(14): a = tau * i / 14; r = g.uniform(230, 290); blob((r * C(a), r * SN(a), -10), (g.uniform(50, 80), g.uniform(50, 80), g.uniform(45, 95)), rough(M(("#6ca878", "#7cb486", "#5c9870")[i % 3], var=.15, scale=.03), .2, 1), i, None, .25, 3)
    cl = M("#fff6e6", emit=.95, fogon=False)
    for i in range(16): a = tau * i / 16 + g.uniform(-.1, .1); r = 330; h = g.uniform(95, 170); [blob((r * C(a) - SN(a) * q * 16, r * SN(a) + C(a) * q * 16, h + g.uniform(-3, 5)), (g.uniform(22, 32), g.uniform(22, 32), g.uniform(12, 19)), cl, i * 5 + q, None, .16, 3) for q in (-1.6, -.5, .6, 1.5)]
VW.SETS["arena"] = build_arena
def wood(): return rough(M("#a86a38", kind="bark", var=.22), 2.2, 1.0), rough(M("#c88a4c", kind="bark", var=.2), 2.2, 1.0), M("#ffc04a", emit=3.2, fogon=False), rough(M("#5aa84a", var=.2), 5, .8)
def hand(parent, z, s, closed=True, seed=0):  # a blocky wooden hand on top of a forearm that comes up at 0
    w1, w2, gl, ms = wood(); g = random.Random(seed); r = lambda k=4: tuple(math.radians(g.uniform(-k, k)) for _ in range(3)); B = lambda c, d, m, b=.12, k=3: box(tuple(q * s for q in c), tuple(q * s for q in d), m, rot=r(k), bevel=b * s, parent=parent)
    L = z / s
    for i in range(7): a = tau * i / 7; cyl(tuple(q * s for q in (1.5 * C(a), 1.3 * SN(a), -2)), tuple(q * s for q in (1.05 * C(a + .5), .95 * SN(a + .5), L)), .72 * s, .5 * s, w1 if i % 2 else w2, 8, parent, .3 * s, 7, seed + i)
    [cyl(tuple(q * s for q in (1.62 * C(a), 1.45 * SN(a), .5)), tuple(q * s for q in (1.2 * C(a + .4), 1.12 * SN(a + .4), L - .4)), .1 * s, .06 * s, gl, 6, parent, .25 * s, 6, seed + 3) for a in (-1.2, -2.2, .4)]
    B((0, 0, L + 1.5), (4.0, 2.4, 3.2), w2, .3)
    for i in range(4):
        x = -1.5 + i * 1.0
        if closed: B((x, -1.5, L + 2.3), (.92, 1.5, 1.35), w1 if i % 2 else w2, .2); B((x, -1.75, L + 1.05), (.9, 1.1, 1.3), w2 if i % 2 else w1, .2)
        else: B((x * 1.1, -.2, L + 4.1 + .3 * (i in (1, 2))), (.85, 1.1, 2.4), w1 if i % 2 else w2, .2, 7); B((x * 1.18, -.7, L + 5.9 + .4 * (i in (1, 2))), (.78, 1.0, 1.5), w2 if i % 2 else w1, .2, 8)
    B((2.0 if not closed else 1.2, -2.2 if closed else -.6, L + 1.2), (2.3, 1.0, 1.0) if closed else (1.6, 1.1, 2.3), w1, .2, 8); [B((g.uniform(-1.6, 1.6), g.uniform(-.6, 1.0), L + 3.15), (g.uniform(.6, 1.3), g.uniform(.6, 1.0), .3), ms, .12) for _ in range(4)]
_p0 = VW.build_props
def build_props():
    _p0(); g = random.Random(8); w1, w2, gl, ms = wood(); pm, tr = pines(), M("#6a4428", kind="bark")
    def col(n): F.CUR[0] = n; e = F.empty(n, (0, 0, -300)); link(e); X[n] = e; return e
    hand(col("wfist"), 15, 3.4, True, 2); [hand(col(f"warm{k}"), 6.5, 1.0, False, 5 + k) for k in range(3)]
    e = col("rubble"); st = rough(M("#c89a68", var=.15), 3, .8); [box((r * C(a), r * SN(a), .4), (g.uniform(1, 3.2),) * 3, st, rot=(g.uniform(-1, 1), g.uniform(-1, 1), a), bevel=.15, parent=e) for a, r in [(tau * i / 26 + g.uniform(-.1, .1), g.uniform(7.2, 10.5)) for i in range(26)]]
    e = col("dust"); [link(o) for o in ()]; X["dustm"] = powers.soft("#fff0d8", "#e8c088", .25, 2.2, .34); [(lambda o: (link(o), setattr(o, "location", (r * C(a), r * SN(a), g.uniform(.5, 4)))))(powers._soft(powers._obj("d", *powers._cloud(g.uniform(1.6, 3.4), k), X["dustm"], e))) for k, (a, r) in enumerate([(tau * i / 22, g.uniform(9, 14)) for i in range(22)])]
    for q in ("fireL", "fireR"): e = col(q); powers._fire(e, (0, 0, -.5), 1.5); [link(o) for o in e.children_recursive]
    e = col("splint"); cyl((0, 0, -.1), (.1, 0, .75), .1, .03, M("#ffc04a", emit=5, fogon=False), 6, e); link(VW._sphere((0, 0, .1), (.3, .3, .3), powers.soft("#ffe08a", "#ffb030", 1.2, 2.6, .5), 16)).parent = e
    # the Lumberjack: iron boxes, a slit of light, a saw for a hand
    e = col("jack"); ir = rough(M("#8a96aa", metal=.45, rough=.4, var=.12), 4, .3); dk = rough(M("#5c6678", metal=.45, rough=.5, var=.12), 4, .3); rd = M("#d8402e", var=.08); ey = M("#ff7a2a", emit=6, fogon=False); ed = M("#e6ecf4", metal=.9, rough=.2, var=.04)
    [box(c, s, m, parent=e, bevel=.14) for c, s, m in (((-.95, 0, 1.6), (1.7, 1.8, 3.2), dk), ((.95, 0, 1.6), (1.7, 1.8, 3.2), dk), ((0, 0, 5.0), (4.2, 2.4, 3.8), ir), ((0, -.1, 3.4), (4.4, 2.6, .7), rd), ((-2.9, 0, 6.3), (2.1, 2.6, 1.5), dk), ((2.9, 0, 6.3), (2.1, 2.6, 1.5), dk), ((0, 0, 8.0), (2.2, 2.1, 2.0), ir), ((0, 0, 9.15), (2.5, 2.4, .5), rd), ((0, -1.06, 8.15), (1.5, .1, .28), ey), ((0, -1.12, 7.4), (1.2, .2, .5), dk), ((-2.95, -.3, 4.4), (1.4, 1.6, 2.6), ir), ((-2.95, -.4, 2.8), (1.6, 1.8, 1.0), dk), ((2.95, -.9, 4.9), (1.4, 3.0, 1.5), ir))]
    [cyl((x, -1.22, z), (x, -1.34, z), .16, .16, ed, 10, e) for x in (-1.7, 1.7) for z in (3.9, 5.0, 6.1)]; [cyl((sx * .7, 1.4, 6), (sx * .7, 1.4, 9.6), .32, .4, dk, 12, e) for sx in (-1, 1)]
    h = F.empty("saw", (2.95, -3.6, 5.0)); link(h); h.parent = e; X["saw"] = h; n = 26; pts = [((2.5 if i % 2 else 2.05) * C(tau * i / (2 * n)), (2.5 if i % 2 else 2.05) * SN(tau * i / (2 * n))) for i in range(2 * n)]; mesh([(-.09, a, b) for a, b in pts] + [(.09, a, b) for a, b in pts], [tuple(range(2 * n)), tuple(range(2 * n, 4 * n))[::-1]] + [(i, i + 2 * n, (i + 1) % (2 * n) + 2 * n, (i + 1) % (2 * n)) for i in range(2 * n)], ed, parent=h); cyl((-.3, 0, 0), (.3, 0, 0), .7, .7, rd, 16, h)
    # the forest that stands up
    e = col("titan"); box((0, 0, 30), (44, 26, 46), w1, bevel=3, parent=e); box((0, -1, 58), (54, 28, 14), w2, bevel=3, parent=e); H = F.empty("thead", (0, -4, 66)); link(H); H.parent = e; X["thead"] = H; box((0, 0, 12), (26, 24, 24), w2, bevel=3, parent=H); [box((sx * 6, -12.2, 14), (4.6, 1, 6.4), gl, bevel=.8, parent=H) for sx in (-1, 1)]; box((0, -12.4, 5), (11, .8, 1.4), M("#4a2a14"), bevel=.3, parent=H); [box((sx * 6, -12.6, 20), (7.5, 2, 2), w1, rot=(0, math.radians(sx * 8), 0), bevel=.4, parent=H) for sx in (-1, 1)]
    [pine(g.uniform(-12, 12), g.uniform(-9, 11), 23, g.uniform(1.6, 3.0), pm, tr, H) for _ in range(26)]; [pine(sx * g.uniform(16, 26), g.uniform(-10, 12), 64, g.uniform(1.8, 3.2), pm, tr, e) for sx in (-1, 1) for _ in range(12)]; [box((g.uniform(-20, 20), -14, g.uniform(14, 60)), (g.uniform(4, 9), 1.6, g.uniform(3, 7)), ms, bevel=.7, parent=e) for _ in range(14)]
    [cyl((x, -14, z), (x + g.uniform(-7, 7), -14.4, z + 16), .7, .35, gl, 6, e, 1.6, 7, k) for k, (x, z) in enumerate([(-14, 12), (-3, 26), (9, 14), (16, 34), (-17, 38)])]
    X["tarms"] = []
    for sx in (-1, 1):
        for k in range(5): h = F.empty("ta", (sx * (22 + k), 4 + 3 * k, 54 - 5 * k)); link(h); h.parent = e; h.rotation_euler = (0, math.radians(sx * (28 + 23 * k)), 0); X["tarms"].append((h, sx, k)); hand(h, 30 + 3 * (k % 2), 3.3 if k else 4.2, False, 20 + k + 9 * (sx > 0))
VW.build_props = build_props
