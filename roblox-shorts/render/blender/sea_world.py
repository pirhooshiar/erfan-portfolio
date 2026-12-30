"""Our ocean story (working title: The Boy Who Turned Into the Sea). The set "harbor" (a pier, a hill town, a lighthouse, a rough sea), a kid in a yellow raincoat whose body turns to water piece by piece (cove, cove1 = one arm, cove2 = everything but the head),
props: ship (on a column of water), wall (a wave as high as a mountain with the lanterns of every lost sailor inside), rain."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V, noise
import hero2_world, hair_ugc, film as F, cast, powers, villain_world as VW
from film import M, box, cyl, blob, mesh, link
from splinter_world import rough
X = VW.X; tau = 2 * math.pi; C, SN = math.cos, math.sin
b_ = dict(skin="#c98d62", hair=("#10204a", "#24489c", "#5a8ae8"), style="messy", cloth="#ffc21f", cloth2="#eaa80f", glow="#fff6d8", glow2="#ffffff", legs="#23345c")
for w_ in ("cove", "cove1", "cove2"): cast.CAST[w_] = dict(b_)
def water(): return powers.soft("#1f8fe0", "#c8f6ff", .55, 1.4, .93, rim=True)
def body_water():
    if "bodyw" not in X: X["bodyw"] = seamat("#1478d8", "#6fe0ff", sc_=(1.1, 1.1, .8), th=.57, emit=.32, name="bodyw")
    return X["bodyw"]
_d0 = VW.dress
def dress(r):
    _d0(r)
    if not r.who.startswith("cove"): return
    hair_ugc.apply(r, "messy", None, ("#142a5c", "#2c5cc0", "#74a4f4")); parts = dict(cove=(), cove1=(r.aR,), cove2=(r.aR, r.aL, r.body, r.lL, r.lR))[r.who]
    for o in r.objs:
        if o.type == "MESH" and o.parent in parts:
            for sl in o.material_slots: sl.material = body_water()
VW.dress = dress
VW.MOOD["dusk"] = dict(hor="#ffb46a", top="#3a58c8", amb=.75, sun=("#ffc080", 3.6, (.45, -.55, -.5)), fog=("#ffc090", 60, 420, .5), key=("#fff0dc", 1.0), rim=("#ffb860", 2.2))
VW.MOOD["storm"] = dict(hor="#7ad0d0", top="#2a50a0", amb=1.05, sun=("#e8f0ff", 2.8, (.35, .5, -.7)), fog=("#58a8ac", 50, 330, .6), key=("#fff2ec", 1.7), rim=("#a8f0ff", 2.6))
VW.SETMOOD["harbor"] = "storm"
def seamat(lo, hi, foam="#eafff8", sc_=(.22, .22, .22), th=.62, emit=.18, name="sea"):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; L = t.links.new; b = t.nodes["Principled BSDF"]; tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0]); cr = N("ShaderNodeValToRGB"); L(sp.outputs[2], cr.inputs[0]); cr.color_ramp.elements[0].color = cast.lin(lo); cr.color_ramp.elements[1].color = cast.lin(hi)
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sc_; L(tc.outputs["Object"], mp.inputs[0]); nz = N("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 8; nz.inputs["Distortion"].default_value = 1.6; nz.inputs["Scale"].default_value = 1; L(mp.outputs[0], nz.inputs[0]); r = N("ShaderNodeValToRGB"); L(nz.outputs[0], r.inputs[0]); r.color_ramp.elements[0].position = th; r.color_ramp.elements[0].color = (0, 0, 0, 1); r.color_ramp.elements[1].position = th + .09; r.color_ramp.elements[1].color = (.8, .8, .8, 1)
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(r.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = cast.lin(foam); L(mx.outputs[2], b.inputs["Base Color"]); L(mx.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit; b.inputs["Roughness"].default_value = .28; F.fogged(m); return m
def build_harbor():
    F.CUR[0] = "harbor"; g = random.Random(6); n = 150; W = 300; vs = []
    for j in range(n + 1):
        for i in range(n + 1): x = -W + 2 * W * i / n; y = -60 + 420 * j / n; vs.append((x, y, 1.3 * noise.noise((x * .05, y * .07, 0)) * 2 + .9 * noise.noise((x * .16, y * .2, 4))))
    mesh(vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], seamat("#0c5a78", "#2ab4b0", sc_=(.1, .16, .1), th=.6), True)
    wd = [rough(M(c, var=.07), 3, .5) for c in ("#b8844e", "#c8965c", "#a87442")]; dk = rough(M("#6a4828", var=.15, kind="bark"), 3, .6); rp = M("#e8d0a0", var=.08)
    [box((g.uniform(-.1, .1), -34 + 1.25 * k, 3.0), (9.4, 1.15, .35), wd[k % 3], rot=g.uniform(-1, 1), bevel=.06) for k in range(44)]; [cyl((sx * 4.4, y, -4), (sx * 4.4, y, 5.2), .42, .4, dk, 10) for sx in (-1, 1) for y in range(-32, 22, 9)]
    for sx in (-1, 1):
        for y in range(-32, 13, 9): pts = [(sx * 4.4, y + 9 * q / 8, 5.0 - 1.1 * math.sin(math.pi * q / 8)) for q in range(9)]; [cyl(pts[q], pts[q + 1], .1, .1, rp, 6) for q in range(8)]
    st = rough(M("#8a8f98", var=.2), 1.2, 1); [blob((56 + g.uniform(-9, 9), 74 + g.uniform(-9, 9), 1), (g.uniform(5, 9),) * 3, st, k, None, .35, 2) for k in range(9)]
    for k in range(6): cyl((56, 74, 5 + 5 * k), (56, 74, 10 + 5 * k), 4.2 - .3 * k, 3.9 - .3 * k, M("#f4efe4" if k % 2 else "#e0483a", var=.06), 24)
    cyl((56, 74, 35), (56, 74, 36), 3.6, 3.6, dk, 24); cyl((56, 74, 36), (56, 74, 40), 2.0, 2.0, M("#ffe48a", emit=5, fogon=False), 20); cyl((56, 74, 40), (56, 74, 43.5), 3.1, .1, M("#e0483a"), 24)
    hill = rough(M("#5a8a5a", var=.2, scale=.08), .5, 1); blob((-78, 92, -14), (62, 50, 44), hill, 3, None, .14, 3); cols = ("#e8785a", "#f0c878", "#7ab8d8", "#e8e0cc", "#a8c890", "#d898a8")
    for k in range(30):
        x = -128 + 100 * g.random(); y = 48 + 34 * g.random(); u = 1 - ((x + 78) / 62) ** 2 - ((y - 92) / 50) ** 2
        if u < .08: continue
        z = -14 + 44 * math.sqrt(u) - 1; w = g.uniform(6, 8.5); h = g.uniform(6, 9); c = rough(M(cols[k % 6], var=.08, kind="siding"), 4, .3); rf = M(("#a04a38", "#4a5a7a", "#7a5a48")[k % 3], var=.12, kind="tiles"); box((x, y, z + h / 2 - 2), (w, w, h + 4), c); mesh([(-w * .6, -w * .6, 0), (w * .6, -w * .6, 0), (w * .6, w * .6, 0), (-w * .6, w * .6, 0), (0, -w * .6, w * .6), (0, w * .6, w * .6)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], rf, loc=(x, y, z + h)); [box((x + sx * w * .24, y - w / 2 - .06, z + h * .5), (1.3, .1, 1.7), M("#ffdc7a", emit=2.4, fogon=False), bevel=0) for sx in (-1, 1)]
    cl = [rough(M(c, var=.1, fogon=False), .2, 1) for c in ("#a8b4dc", "#bcc4e4", "#98a4d0")]; X["clouds"] = [blob((330 * C(a), 330 * SN(a) + 60, h), (g.uniform(40, 62), g.uniform(30, 40), g.uniform(16, 26)), cl[k % 3], k, None, .2, 3) for k, (a, h) in enumerate([(math.pi * (.02 + .96 * i / 17), g.uniform(110, 190)) for i in range(18)])]
VW.SETS["harbor"] = build_harbor
_p0 = VW.build_props
def build_props():
    _p0(); g = random.Random(3)
    def col(n): F.CUR[0] = n; e = F.empty(n, (0, 0, -400)); link(e); X[n] = e; return e
    e = col("ship"); hl = rough(M("#b8402e", kind="siding", var=.12), 3, .5); tr = M("#ffd06a", var=.06); sl = M("#fff2d8", var=.05); dk = rough(M("#7a5432", kind="bark"), 3, .5); vs = []; ns = 14
    for i in range(ns + 1): u = i / ns; w = 3.9 * math.sin(math.pi * min(1, .16 + u * .84)) ** .6 + .05; x = -11 + 22 * u; k = 1.8 * (2 * u - 1) ** 2; vs += [(x, -w, 4.2 + k), (x, -w * .82, 1.6 + k * .5), (x, 0, -1.2 + k * .9), (x, w * .82, 1.6 + k * .5), (x, w, 4.2 + k)]
    mesh(vs, [(5 * i + q, 5 * i + 5 + q, 5 * i + 6 + q, 5 * i + 1 + q)[::-1] for i in range(ns) for q in range(4)] + [(5 * i, 5 * i + 4, 5 * i + 9, 5 * i + 5) for i in range(ns)] + [(0, 1, 2, 3, 4), tuple(5 * ns + q for q in (4, 3, 2, 1, 0))], hl, parent=e)
    [cyl(vs[5 * i + q], vs[5 * i + 5 + q], .28, .28, tr, 8, e) for i in range(ns) for q in (0, 4)]
    for x, h in ((-5, 15), (1.5, 19), (7, 14)):
        cyl((x, 0, 2), (x, 0, h + 3), .32, .2, dk, 10, e)
        for z0, z1, w in ((5.4, 5.4 + (h - 5) * .5, 4.6), (5.8 + (h - 5) * .5, h, 3.5)):
            cyl((x, -w, z1), (x, w, z1), .16, .16, dk, 8, e); nn = 8; mesh([(x - 1.6 * math.sin(math.pi * j / nn) * (1 - .3 * (2 * i / nn - 1) ** 2), -w + 2 * w * i / nn, z0 + (z1 - z0) * j / nn) for j in range(nn + 1) for i in range(nn + 1)], [(j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9) for j in range(nn) for i in range(nn)], sl if z0 < 6 else M("#ffb84a", var=.05), True, parent=e)
        mesh([(x, 0, h + 3), (x - 3, .1, h + 2.4), (x, 0, h + 1.6)], [(0, 1, 2)], M("#3f8fff"), parent=e)
    e = col("column"); wm = water(); fm = powers.soft("#ffffff", "#bff4ff", .7, 1.6, .9); n = 28; r = lambda z: 4.6 + 3.8 * (1 - z) ** 3 + 5 * max(0, z - .72)
    mesh([((r(j / 24) + .5 * math.sin(3 * tau * i / n + j * .5)) * C(tau * i / n + j * .07), (r(j / 24) + .5 * math.sin(3 * tau * i / n + j * .5)) * SN(tau * i / n + j * .07), 30 * j / 24) for j in range(25) for i in range(n)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(24) for i in range(n)], seamat("#0f7fb0", "#7af0f0", sc_=(.5, .5, .1), th=.56, emit=.4, name="colm"), True, parent=e)
    for k in range(60): a = tau * g.random(); top = k % 2; q = powers._soft(powers._obj("f", *powers._cloud(g.uniform(.7, 1.7), k), fm, e)); link(q); q.location = ((7 if top else 9.5) * C(a), (7 if top else 9.5) * SN(a), g.uniform(28, 31) if top else g.uniform(-.5, 2))
    e = col("wall"); nx, nz_ = 90, 40; H = 92; vs = []
    for j in range(nz_ + 1):
        u = j / nz_
        for i in range(nx + 1): x = -190 + 380 * i / nx; w = noise.noise((x * .02, u * 1.2, 3)) * 9; vs.append((x, 34 * (1 - u) ** 0 - 40 * (1 - u) ** 3 - 34 * max(0, u - .62) ** 1.5 * 3.2 + w + .0016 * x * x * -1, H * (u - .14 * max(0, u - .8) * 5 * u) + noise.noise((x * .035, 7, 0)) * 11 * u))
    mesh(vs, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz_) for i in range(nx)], seamat("#06364e", "#35c4b8", sc_=(.09, .05, .022), th=.61, emit=.3, name="wallm"), True, parent=e)
    fm2 = M("#f4fffc", emit=.45, var=.03)
    for i in range(0, nx, 1): p = V(vs[nz_ * (nx + 1) + i]); blob(tuple(p + V((g.uniform(-2, 2), -1, g.uniform(-1, 2)))), (g.uniform(3, 6), g.uniform(2.5, 4), g.uniform(2.2, 4.2)), fm2, i, e, .35, 2)
    lm = M("#ffd060", emit=7, fogon=False); gl = powers.soft("#ffe08a", "#ffb040", 1.0, 2.8, .4)
    for k in range(120): j = g.randint(4, 30); i = g.randint(12, nx - 12); p = V(vs[j * (nx + 1) + i]) + V((0, -1.6, 0)); s = g.uniform(.5, 1.0); box(tuple(p), (s, s, s * 1.4), lm, bevel=.1, parent=e); o = VW._sphere(tuple(p), (s * 3.2,) * 3, gl, 16); link(o); o.parent = e
    e = col("rain"); rm = powers.mat("#dffaff", .7, alpha=.55); rv = []; rf = []
    for k in range(420): x, y, z = g.uniform(-14, 14), g.uniform(-2, 34), g.uniform(0, 26); q = len(rv); l = g.uniform(.7, 1.5); rv += [(x, y, z), (x + .035, y, z), (x + .035 - .22 * l, y, z - l), (x - .22 * l, y, z - l)]; rf.append((q, q + 1, q + 2, q + 3))
    o = mesh(rv, rf, rm, parent=e)
    e = col("drips"); dm = water(); [(lambda o: (link(o), setattr(o, "location", (g.uniform(-.9, .9), g.uniform(-.8, .5), g.uniform(-2.6, .6)))))((lambda q: (setattr(q, "parent", e), q)[1])(VW._sphere((0, 0, 0), (g.uniform(.05, .15),) * 3, dm, 16))) for k in range(26)]
VW.build_props = build_props
