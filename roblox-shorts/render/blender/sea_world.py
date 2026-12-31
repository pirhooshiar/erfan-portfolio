"""Our ocean story (working title: The Boy Who Turned Into the Sea). The set "harbor" (a pier, a hill town, a lighthouse, a rough sea), a kid in a yellow raincoat whose body turns to water piece by piece (cove, cove1 = one arm, cove2 = everything but the head),
props: ship (on a column of water), wall (a wave as high as a mountain with the lanterns of every lost sailor inside), rain."""
import math, random, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V, noise
import hero2_world, hair_ugc, film as F, cast, powers, villain_world as VW
from film import M, box, cyl, blob, mesh, link
import numpy as np, os
import cine_look
X = VW.X; tau = 2 * math.pi; C, SN = math.cos, math.sin
def rough(m, sc_=6.0, k=.35):  # relief on a flat material
    if m.get("rg"): return m
    m["rg"] = 1; t = m.node_tree; b = t.nodes["Principled BSDF"]; tc = t.nodes.new("ShaderNodeTexCoord"); n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc_; n.inputs["Detail"].default_value = 6; u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = k; u.inputs["Distance"].default_value = .12
    t.links.new(tc.outputs["Object"], n.inputs[0]); t.links.new(n.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"]); return m
b_ = dict(skin="#c98d62", hair=("#10204a", "#24489c", "#5a8ae8"), style="messy", cloth="#ffc21f", cloth2="#eaa80f", glow="#fff6d8", glow2="#ffffff", legs="#23345c")
KIDS = ("cove", "cove1", "cove3", "cove4", "cove2")  # all of him; one arm; both arms; arms and legs; everything but the head
for w_ in KIDS: cast.CAST[w_] = dict(b_)
def P_(skin, cloth, legs, style="messy", **k): return dict(skin=skin, hair=("#2a1a14", "#5a3a28", "#8a6048"), style=style, cloth=cloth, cloth2=cloth, glow="#fff6d8", glow2="#ffffff", legs=legs, **k)
cast.CAST.update(smom=P_("#c98d62", "#ff7a5c", "#3a4a7a"), sdad=P_("#b87c54", "#ffc21f", "#23345c", stubble=1), sdadw=P_("#7fdcff", "#2aa0e8", "#1f80c8"), tA=P_("#f1c9a8", "#38b878", "#4a3a5a"), tB=P_("#8a5a3c", "#b06aff", "#2a3a5a"), tC=P_("#f0c8a6", "#3f8fff", "#5a4a3a"), tD=P_("#c98d62", "#ff5a7a", "#2a4a4a"), tE=P_("#f3cbb0", "#ff8a2e", "#3a5a8a"))
UGC = dict(smom=("layers", None, ("#5a1a10", "#a83a20", "#e87848")), sdad=("messy", None, ("#142a5c", "#2c5cc0", "#74a4f4")), sdadw=("messy", None, ("#1f7fd0", "#4fc0ff", "#c8f6ff")), tA=("wavy", None, ("#8a5a14", "#e0b040", "#fff0a8")), tB=("messy", None, ("#0a080c", "#1d191f", "#4a424c")), tC=("wavy", None, ("#4a2410", "#8a4a24", "#c88850")), tD=("layers", None, ("#120e10", "#2a2226", "#54464c")), tE=("messy", None, ("#7a2408", "#e0561c", "#ffa060")))
def water(): return powers.soft("#1f8fe0", "#c8f6ff", .55, 1.4, .93, rim=True)
def body_water():
    if "bodyw" not in X: X["bodyw"] = seamat("#1478d8", "#6fe0ff", sc_=(1.1, 1.1, .8), th=.57, emit=.32, name="bodyw")
    return X["bodyw"]
_d0 = VW.dress
def dress(r):
    _d0(r)
    if r.who in UGC: hair_ugc.apply(r, *UGC[r.who])
    if r.who not in KIDS + ("sdadw",): return
    if r.who != "sdadw": hair_ugc.apply(r, "messy", None, ("#142a5c", "#2c5cc0", "#74a4f4"))
    al = (r.aR, r.aL, r.body, r.lL, r.lR); parts = dict(cove=(), cove1=(r.aR,), cove3=(r.aR, r.aL), cove4=(r.aR, r.aL, r.lL, r.lR), cove2=al, sdadw=al)[r.who]
    for o in r.objs:
        if o.type == "MESH" and o.parent in parts:
            for sl in o.material_slots: sl.material = body_water()
CINE = os.environ.get("CINE", "1") == "1"  # the cine look (cine_look.py); CINE=0 = the older look
HAIR = dict(cove=("#070b1c", "#16285c", "#4a78d0"), sdad=("#060a18", "#142450", "#406ab8"), sdadw=("#0a5a88", "#2aa6dc", "#c0f4ff"), smom=("#2a0a06", "#7a2414", "#d86038"), tA=("#5a3408", "#c08a26", "#ffe08a"), tB=("#050407", "#17131a", "#4a424c"), tC=("#241006", "#643214", "#b87440"), tD=("#0a0608", "#241a20", "#5a4850"), tE=("#4a1404", "#b84412", "#ff9048"))
def dress_c(r):
    _d0(r); k = "cove" if r.who in KIDS else r.who
    if k in HAIR: cine_look.hair(r, HAIR[k], seed=len(k) + ord(k[-1]), long=k in ("smom", "tD"))
    al = (r.aR, r.aL, r.body, r.lL, r.lR); wet = dict(cove1=(r.aR,), cove3=(r.aR, r.aL), cove4=(r.aR, r.aL, r.lL, r.lR), cove2=al, sdadw=al).get(r.who, ())
    for o in r.objs:
        if o.type != "MESH" or o is r.hair: continue
        for sl in o.material_slots:
            if o.parent in wet: sl.material = body_water()
            elif o.parent in al: cine_look.cloth(sl.material)
VW.dress = dress_c if CINE else dress
if CINE: cast.block_face = cine_look.face
VW.MOOD["dusk"] = dict(hor="#ffb46a", top="#3a58c8", amb=.75, sun=("#ffc080", 3.6, (.45, -.55, -.5)), fog=("#ffc090", 60, 420, .5), key=("#fff0dc", 1.0), rim=("#ffb860", 2.2))
VW.MOOD["storm"] = dict(hor="#7ad0d0", top="#2a50a0", amb=1.05, sun=("#e8f0ff", 2.8, (.35, .5, -.7)), fog=("#58a8ac", 50, 330, .6), key=("#fff2ec", 1.7), rim=("#a8f0ff", 2.6))
VW.MOOD["night"] = dict(hor="#4a7ac8", top="#16245c", amb=.95, sun=("#b8ccff", 2.2, (.35, .5, -.7)), fog=("#3f68a8", 50, 330, .6), key=("#ffeede", 1.5), rim=("#8fc0ff", 2.6))
VW.MOOD["day2"] = dict(hor="#c8f0ff", top="#2f8cf0", amb=1.0, sun=("#fff0d8", 3.4, (.4, .5, -.7)), fog=("#c0e8f8", 70, 400, .5), key=("#fff4e4", .9), rim=("#ffffff", 1.4))
VW.MOOD["gloom"] = dict(hor="#ffb070", top="#3a3f9c", amb=.95, sun=("#ffd0a0", 2.2, (.3, .6, -.6)), fog=("#6aa0b8", 60, 420, .5), key=("#fff0dc", 1.7), rim=("#ffc070", 2.4))
VW.MOOD["cabinw"] = dict(hor="#ffc070", top="#ff9a5a", amb=.9, sun=("#ffd8a0", 1.8, (.3, .6, -.6)), fog=("#ffd0a0", 90, 400, .1), key=("#ffd8a0", 1.9), rim=("#ffc070", 1.8))
if CINE:  # deeper light: a strong sun, little fill, coloured air
    VW.MOOD["dusk"] = dict(hor="#ffb488", top="#a8486c", amb=.62, sun=("#ffdcb8", 4.2, (.55, -.45, -.42)), fog=("#f0a084", 60, 400, .6), key=("#fff0e0", .8), rim=("#ff9a50", 3.0))
    VW.MOOD["storm"] = dict(hor="#c8dcb8", top="#1c5a58", amb=.55, sun=("#f4ffe0", 4.0, (.45, .35, -.6)), fog=("#6aa898", 45, 300, .75), key=("#fff4e0", .8), rim=("#d8ffe8", 3.0))
    VW.MOOD["night"] = dict(hor="#4a7cc0", top="#122058", amb=.75, sun=("#c0d4ff", 3.2, (.45, .45, -.6)), fog=("#3460a0", 45, 320, .7), key=("#fff0e0", 1.7), rim=("#80b4ff", 3.4))
    VW.MOOD["day2"] = dict(hor="#bfeaff", top="#1468d8", amb=.7, sun=("#fff0d0", 5.0, (.5, .35, -.6)), fog=("#9cd8f4", 70, 400, .5), key=("#fff4e4", .5), rim=("#ffffff", 1.8))
    VW.MOOD["gloom"] = dict(hor="#ffc890", top="#e08858", amb=.7, sun=("#fff0dc", 3.4, (.45, .4, -.55)), fog=("#5aa090", 60, 420, .5), key=("#fff4e8", 1.3), rim=("#ffd090", 2.8))
    VW.MOOD["cabinw"] = dict(hor="#ffb050", top="#e88a50", amb=.7, sun=("#ffdca8", 1.6, (.3, .6, -.6)), fog=("#ffc080", 90, 400, .1), key=("#ffcf88", 1.7), rim=("#ffa040", 2.4))
VW.SETMOOD["harbor"] = "storm"
def seamat(lo, hi, foam="#eafff8", sc_=(.22, .22, .22), th=.62, emit=.18, name="sea"):
    if CINE: lo, hi, emit = {"sea": ("#02201f", "#0c6a5a", .05), "wallm": ("#043a3c", "#1ea088", .2), "colm": ("#04506a", "#2ab8c0", .22), "bodyw": ("#0868b0", "#30c0f0", .22)}[name]; foam = "#f2fff6"
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; L = t.links.new; b = t.nodes["Principled BSDF"]; tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0]); cr = N("ShaderNodeValToRGB"); L(sp.outputs[2], cr.inputs[0]); cr.color_ramp.elements[0].color = cast.lin(lo); cr.color_ramp.elements[1].color = cast.lin(hi)
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sc_; L(tc.outputs["Object"], mp.inputs[0]); nz = N("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 8; nz.inputs["Distortion"].default_value = 1.6; nz.inputs["Scale"].default_value = 1; L(mp.outputs[0], nz.inputs[0]); r = N("ShaderNodeValToRGB"); L(nz.outputs[0], r.inputs[0]); r.color_ramp.elements[0].position = th; r.color_ramp.elements[0].color = (0, 0, 0, 1); r.color_ramp.elements[1].position = th + .09; r.color_ramp.elements[1].color = (.8, .8, .8, 1)
    fo = cine_look.foamnet(t, mp.outputs[0], {"sea": 1.6, "wallm": 1.5, "colm": 1.5, "bodyw": 1.0}[name], .004, .036 if name == "bodyw" else .05) if CINE else r.outputs[0]
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(fo, mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = cast.lin(foam); L(mx.outputs[2], b.inputs["Base Color"]); L(mx.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit; b.inputs["Roughness"].default_value = .28; F.fogged(m); X.setdefault("flow", []).append((mp, name)); return m
FLOW = dict(sea=(.25, .5, 0), colm=(0, 0, -1.1), wallm=(.05, 0, -.42), bodyw=(0, .2, .9))
def flow(t):
    for mp, n in X.get("flow", ()): v = FLOW[n]; mp.inputs["Location"].default_value = tuple(t * q for q in v)
def sea(t, amp=1.0, z=0.0):  # the surface at time t: rolling swells and chop; amp 0 = flat calm, z = the level
    o, x, y, nz = X["seao"]; h = amp * (1.15 * np.sin(x * .055 + t * 1.3) * np.cos(y * .07 - t * .9) + .75 * np.sin(x * .13 - y * .11 + t * 2.1) + .45 * np.sin(x * .27 + y * .21 - t * 2.9) + nz) + .15 * nz; c = np.empty(len(x) * 3, np.float32); c[0::3] = x; c[1::3] = y; c[2::3] = h; o.data.vertices.foreach_set("co", c); o.data.update(); o.location.z = z
def town_hill(cx, cy, rx, ry, rz, n, seed, face=-1):
    g = random.Random(seed); hill = rough(M("#5a8a5a", var=.2, scale=.08), .5, 1); blob((cx, cy, -14), (rx, ry, rz), hill, 3, None, .14, 3); cols = ("#e8785a", "#f0c878", "#7ab8d8", "#e8e0cc", "#a8c890", "#d898a8")
    for k in range(n):
        x = cx + rx * g.uniform(-.8, .8); y = cy + face * ry * g.uniform(.1, .9); u = 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2
        if u < .1: continue
        z = -14 + rz * math.sqrt(u) - 1; w = g.uniform(6, 8.5); h = g.uniform(6, 9); c = rough(M(cols[k % 6], var=.08, kind="siding"), 4, .3); rf = M(("#a04a38", "#4a5a7a", "#7a5a48")[k % 3], var=.12, kind="tiles"); box((x, y, z + h / 2 - 2), (w, w, h + 4), c)
        mesh([(-w * .6, -w * .6, 0), (w * .6, -w * .6, 0), (w * .6, w * .6, 0), (-w * .6, w * .6, 0), (0, -w * .6, w * .6), (0, w * .6, w * .6)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], rf, loc=(x, y, z + h)); [box((x + sx * w * .24, y + face * (w / 2 + .06), z + h * .5), (1.3, .1, 1.7), M("#ffdc7a", emit=2.4, fogon=False), bevel=0) for sx in (-1, 1)]
def build_harbor():
    F.CUR[0] = "harbor"; g = random.Random(6); n = 150; W = 300; vs = [(-W + 2 * W * i / n, -230 + 590 * j / n, 0) for j in range(n + 1) for i in range(n + 1)]
    o = mesh(vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], seamat("#0c5a78", "#2ab4b0", sc_=(.1, .16, .1), th=.6), True); X["seao"] = (o, np.array([v[0] for v in vs], np.float32), np.array([v[1] for v in vs], np.float32), np.array([.5 * noise.noise((v[0] * .16, v[1] * .2, 4)) for v in vs], np.float32)); VW.wm(sea); VW.wm(flow)
    sd = rough(M("#d8b078", var=.14, scale=.12), .8, .8); mesh([(x, y, -5.5 - .02 * max(0, y) + 1.2 * noise.noise((x * .04, y * .05, 2))) for y in range(-230, 361, 10) for x in range(-300, 301, 10)], [(j * 61 + i, j * 61 + i + 1, (j + 1) * 61 + i + 1, (j + 1) * 61 + i) for j in range(59) for i in range(60)], sd, True)
    rk = rough(M("#7a7a86", var=.2), 1.2, 1); [blob((g.uniform(-60, 60), g.uniform(20, 150), -5.6), (g.uniform(.6, 2.6),) * 3, rk, k, None, .35, 2) for k in range(34)]; [mesh([(x + r * C(q), y + r * SN(q), -4.9) for q, r in [(k * tau / 10 + a, 1.5 if k % 2 else .6) for k in range(10)]], [tuple(range(10))], M("#ff8a5a", var=.06)) for x, y, a in ((-7, 14, 0), (9, 24, .4), (-13, 32, .9), (5, 40, .2))]
    [hull((x, y, -4.4), r_, s_, c) for x, y, r_, s_, c in ((-13, 26, 20, .42, "#3f7fd0"), (15, 42, -34, .5, "#38a878"), (-24, 62, 60, .6, "#d85a3a"))]
    wd = [rough(M(c, var=.07), 3, .5) for c in ("#b8844e", "#c8965c", "#a87442")]; dk = rough(M("#6a4828", var=.15, kind="bark"), 3, .6); rp = M("#e8d0a0", var=.08)
    [box((g.uniform(-.1, .1), -34 + 1.25 * k, 3.0), (9.4, 1.15, .35), wd[k % 3], rot=g.uniform(-1, 1), bevel=.06) for k in range(44)]; [cyl((sx * 4.4, y, -4), (sx * 4.4, y, 5.2), .42, .4, dk, 10) for sx in (-1, 1) for y in range(-32, 22, 9)]
    for sx in (-1, 1):
        for y in range(-32, 13, 9): pts = [(sx * 4.4, y + 9 * q / 8, 5.0 - 1.1 * math.sin(math.pi * q / 8)) for q in range(9)]; [cyl(pts[q], pts[q + 1], .1, .1, rp, 6) for q in range(8)]
    st = rough(M("#8a8f98", var=.2), 1.2, 1); [blob((56 + g.uniform(-9, 9), 74 + g.uniform(-9, 9), 1), (g.uniform(5, 9),) * 3, st, k, None, .35, 2) for k in range(9)]
    for k in range(6): cyl((56, 74, 5 + 5 * k), (56, 74, 10 + 5 * k), 4.2 - .3 * k, 3.9 - .3 * k, M("#f4efe4" if k % 2 else "#e0483a", var=.06), 24)
    cyl((56, 74, 35), (56, 74, 36), 3.6, 3.6, dk, 24); cyl((56, 74, 36), (56, 74, 40), 2.0, 2.0, M("#ffe48a", emit=5, fogon=False), 20); cyl((56, 74, 40), (56, 74, 43.5), 3.1, .1, M("#e0483a"), 24)
    town_hill(-78, 92, 62, 50, 44, 34, 6); town_hill(10, -150, 150, 70, 52, 60, 9, 1)
    if CINE:  # soft clouds: puffs that fade at the edge
        for k in range(22):
            a, h, w_ = tau * k / 22 + g.uniform(-.06, .06), g.uniform(95, 200), g.uniform(60, 105); ex = V((-SN(a), C(a), 0)); c0 = V((330 * C(a), 330 * SN(a) + 60, h)); hh = w_ * g.uniform(.34, .5)
            q = mesh([tuple(c0 + ex * (x * w_) + V((0, 0, z * hh))) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], cine_look.cloud(k)); q.visible_shadow = False; cp = q.data.attributes.new("cp", "FLOAT_VECTOR", "POINT"); cp.data.foreach_set("vector", [-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0])
    else:
        cl = [rough(M(c, var=.1, fogon=False), .2, 1) for c in ("#a8b4dc", "#bcc4e4", "#98a4d0")]; X["clouds"] = [blob((330 * C(a), 330 * SN(a) + 60, h), (g.uniform(40, 62), g.uniform(30, 40), g.uniform(16, 26)), cl[k % 3], k, None, .2, 3) for k, (a, h) in enumerate([(tau * i / 32, g.uniform(110, 190)) for i in range(32)])]
VW.SETS["harbor"] = build_harbor
def hull(loc, rz, s_, col, parent=None):  # a wooden boat, bow to +x
    e = F.empty("hull", loc); link(e); e.parent = parent; e.rotation_euler = (0, 0, math.radians(rz)); e.scale = (s_,) * 3; hl = rough(M(col, kind="siding", var=.12), 3, .5); tr = M("#ffd06a", var=.06); vs = []; ns = 14
    for i in range(ns + 1): u = i / ns; w = 3.9 * math.sin(math.pi * min(1, .16 + u * .84)) ** .6 + .05; x = -11 + 22 * u; k = 1.8 * (2 * u - 1) ** 2; vs += [(x, -w, 4.2 + k), (x, -w * .82, 1.6 + k * .5), (x, 0, -1.2 + k * .9), (x, w * .82, 1.6 + k * .5), (x, w, 4.2 + k)]
    mesh(vs, [(5 * i + q, 5 * i + 5 + q, 5 * i + 6 + q, 5 * i + 1 + q)[::-1] for i in range(ns) for q in range(4)] + [(5 * i, 5 * i + 4, 5 * i + 9, 5 * i + 5) for i in range(ns)] + [(0, 1, 2, 3, 4), tuple(5 * ns + q for q in (4, 3, 2, 1, 0))], hl, parent=e); [cyl(vs[5 * i + q], vs[5 * i + 5 + q], .28, .28, tr, 8, e) for i in range(ns) for q in (0, 4)]; return e
def lantern(parent, col="#ffd060", s=1.0, loc=(0, 0, 0)):  # hangs from its ring at loc
    e = F.empty("lan", loc); link(e); e.parent = parent; e.scale = (s,) * 3; dk = M("#3a3a4a", metal=.4, rough=.4); box((0, 0, -.55), (.62, .62, .8), M(col if col[1] > "8" else "#1e8cff", emit=5 if col[1] > "8" else 2.6, fogon=False), bevel=.08, parent=e); [box((0, 0, z), (.84, .84, .14), dk, bevel=.03, parent=e) for z in (-.1, -1.0)]; [box((sx * .36, sy * .36, -.55), (.09, .09, .85), dk, bevel=0, parent=e) for sx in (-1, 1) for sy in (-1, 1)]; cyl((0, 0, -.05), (0, 0, .2), .3, .06, dk, 10, e)
    o = VW._sphere((0, 0, -.55), (1.5,) * 3, powers.soft(*(("#58b8ff", "#2a7cff") if col[1] < "8" else ("#ffd060", "#ff9a30")), 1.6, .2 if CINE else .3, .5 if CINE else .75), 16); link(o); o.parent = e; o.visible_shadow = False; return e
VW.MOOD["cabin"] = dict(hor="#5a9ac0", top="#3a5a90", amb=.8, sun=("#cfe4ff", 1.2, (.3, .6, -.6)), fog=("#7ab0c8", 90, 400, .1), key=("#ffd8a0", 1.7), rim=("#8fd0ff", 1.8)); VW.SETMOOD["cabin"] = "cabin"
if CINE: VW.MOOD["cabin"] = dict(hor="#6ab0b8", top="#345a70", amb=.72, sun=("#c8e0ff", 1.3, (.3, .6, -.6)), fog=("#6aa0a8", 90, 400, .1), key=("#ffdca8", 1.9), rim=("#70c0d8", 2.2))
def build_cabin():
    F.CUR[0] = "cabin"; wd = [rough(M(c, var=.07), 3, .5) for c in ("#c08a54", "#b47c48", "#cc9862")]; dk = rough(M("#6a4828", var=.1), 3, .5); g = random.Random(2)
    [box((0, -14 + 1.5 * k, -.1), (30, 1.42, .2), wd[k % 3], bevel=.03) for k in range(16)]; P = F.empty("cw", (0, 8, 0)); link(P); F.wall(30, 13, [(2.2, 3.4, 8.6, 9.2)], rough(M("#7ab0a8", var=.06, kind="siding"), 4, .3), P)
    for sx in (-1, 1): box((sx * 12, -2, 6.5), (.4, 22, 13), rough(M("#6aa098", var=.06, kind="siding"), 4, .3), bevel=0)
    w = dk; [box(c, s_, w, bevel=.05) for c, s_ in (((5.4, 7.6, 3.3), (7.2, .6, .35)), ((5.4, 7.6, 9.3), (7.0, .5, .35)), ((2.1, 7.6, 6.3), (.35, .5, 6.2)), ((8.7, 7.6, 6.3), (.35, .5, 6.2)), ((5.4, 7.7, 6.3), (.2, .3, 6)), ((5.4, 7.7, 6.3), (6.6, .3, .2)))]
    box((-5.4, 4.4, 3.0), (6.0, 3.0, .35), dk, bevel=.08); [box((-5.4 + sx * 2.6, 4.4 + sy * 1.1, 1.4), (.4, .4, 2.9), dk) for sx in (-1, 1) for sy in (-1, 1)]; lantern(None, "#ffd060", 1.0, (-7.2, 4.4, 4.25)); box((-6.2, 7.6, 8.0), (3.4, .16, 2.6), M("#fff2d8"), bevel=.03); box((-6.2, 7.5, 8.0), (3.0, .1, 2.2), M("#58c0e8"), bevel=0); mesh([(-7.0, 7.42, 7.5), (-5.4, 7.42, 7.5), (-5.8, 7.42, 7.0), (-6.6, 7.42, 7.0)], [(0, 3, 2, 1)], M("#e0483a")); mesh([(-6.2, 7.42, 7.6), (-5.4, 7.42, 7.6), (-6.2, 7.42, 8.7)], [(0, 1, 2)], M("#ffffff"))
    cyl((-1.0, 1.4, 0), (-1.0, 1.4, .06), 4.4, 4.4, rough(M("#e0584a", var=.05), 5, .5), 40); cyl((-1.0, 1.4, .06), (-1.0, 1.4, .08), 3.4, 3.4, M("#ffe0a8", var=.05), 40); [cyl((-10.6, 7.3, 5.8), (-10.6, 7.0, 5.6), .1, .1, dk, 8)]; box((-10.4, 7.2, 4.3), (1.8, .5, 3.0), M("#ffc21f", var=.05), bevel=.2)
    s_ = mesh([(-60, 40, 1.6), (90, 40, 1.6), (90, 140, 3), (-60, 140, 3)], [(0, 1, 2, 3)], M("#2a90a0", emit=.2))
VW.SETS["cabin"] = build_cabin
_p0 = VW.build_props
def build_props():
    _p0(); g = random.Random(3)
    def col(n): F.CUR[0] = n; e = F.empty(n, (0, 0, -400)); link(e); X[n] = e; return e
    e = col("ship"); tr = M("#ffd06a", var=.06); sl = M("#fff2d8", var=.05); dk = rough(M("#7a5432", kind="bark"), 3, .5); hull((0, 0, 0), 0, 1, "#b8402e", e)
    for x, h in ((-5, 15), (1.5, 19), (7, 14)):
        cyl((x, 0, 2), (x, 0, h + 3), .32, .2, dk, 10, e)
        for z0, z1, w in ((5.4, 5.4 + (h - 5) * .5, 4.6), (5.8 + (h - 5) * .5, h, 3.5)):
            cyl((x, -w, z1), (x, w, z1), .16, .16, dk, 8, e); nn = 8; mesh([(x - 1.6 * math.sin(math.pi * j / nn) * (1 - .3 * (2 * i / nn - 1) ** 2), -w + 2 * w * i / nn, z0 + (z1 - z0) * j / nn) for j in range(nn + 1) for i in range(nn + 1)], [(j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9) for j in range(nn) for i in range(nn)], sl if z0 < 6 else M("#ffb84a", var=.05), True, parent=e)
        mesh([(x, 0, h + 3), (x - 3, .1, h + 2.4), (x, 0, h + 1.6)], [(0, 1, 2)], M("#3f8fff"), parent=e)
    fm = powers.soft("#ffffff", "#bff4ff", .7, 1.6, .9); cmat = seamat("#0f7fb0", "#7af0f0", sc_=(.5, .5, .1), th=.56, emit=.4, name="colm"); cmat2 = seamat("#1a90d0", "#9af4ff", sc_=(.9, .9, .3), th=.58, emit=.45, name="colm")
    def column(e, r, H, m, foam, fz, bend=0.0, n=24, ns=24):
        mesh([(bend * (j / ns) ** 2 + (r(j / ns) * (1 + .1 * math.sin(3 * tau * i / n + j * .5))) * C(tau * i / n + j * .07), (r(j / ns) * (1 + .1 * math.sin(3 * tau * i / n + j * .5))) * SN(tau * i / n + j * .07), H * j / ns) for j in range(ns + 1) for i in range(n)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(ns) for i in range(n)] + [tuple(ns * n + i for i in range(n))], m, True, parent=e)
        for k in range(foam): a = tau * g.random(); top = k % 2; q = VW._sphere((0, 0, 0), (fz * g.uniform(.6, 1.3),) * 3, fm, 14); link(q); q.parent = e; R_ = r(1) * .8 if top else r(0); q.location = (bend * top + R_ * C(a), R_ * SN(a), H + g.uniform(-.4, .6) * fz if top else g.uniform(-.3, .8) * fz)
    column(col("column"), lambda z: 4.6 + 3.8 * (1 - z) ** 3 + 5 * max(0, z - .72), 30, cmat, 60, 1.5)
    for k in range(3): column(col(f"jet{k}"), lambda z: .95 + .9 * (1 - z) ** 3 + (.55 * math.sin(math.pi * min(1, max(0, (z - .74) / .26))) if z > .74 else 0) - .35 * max(0, z - .9) * 10 * .9, 8, cmat2, 16, .32, 1.6)
    e = col("wall"); nx, nz_ = 90, 40; H = 92; vs = []
    for j in range(nz_ + 1):
        u = j / nz_
        for i in range(nx + 1): x = -190 + 380 * i / nx; w = noise.noise((x * .02, u * 1.2, 3)) * 9; vs.append((x, 34 * (1 - u) ** 0 - 40 * (1 - u) ** 3 - 34 * max(0, u - .62) ** 1.5 * 3.2 + w + .0016 * x * x * -1, H * (u - .14 * max(0, u - .8) * 5 * u) + noise.noise((x * .035, 7, 0)) * 11 * u))
    mesh(vs, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz_) for i in range(nx)], seamat("#06364e", "#35c4b8", sc_=(.09, .05, .022), th=.61, emit=.3, name="wallm"), True, parent=e)
    fm2 = M("#f4fffc", emit=.8, var=.03)
    if CINE:  # spray: soft white puffs in three sizes instead of lumps
        sp = powers.soft("#ffffff", "#d8fff0", .9, .45, .95)
        for i in range(nx * 5): p = V(vs[nz_ * (nx + 1) + g.randint(1, nx - 1)]); k_ = g.random(); z_ = 5 * k_ - 3.5; q = VW._sphere(tuple(p + V((g.uniform(-3, 3), -2 * g.random(), z_))), (g.uniform(2.6, 5.2) * (1.15 - .7 * k_),) * 3, sp, 12); link(q); q.parent = e; q.scale.z *= .62; q.visible_shadow = False
    else:
        for i in range(0, nx, 1): p = V(vs[nz_ * (nx + 1) + i]); X.setdefault("wtop", p); blob(tuple(p + V((g.uniform(-2, 2), -1, g.uniform(-1, 2)))), (g.uniform(3, 6), g.uniform(2.5, 4), g.uniform(2.2, 4.2)), fm2, i, e, .35, 2)
    lm = M("#ffe890", emit=9, fogon=False); gl = powers.soft("#ffd060", "#ff9a30", 1.8, .22 if CINE else .3, .55 if CINE else .8); cp = M("#3a2a3a", rough=.5)
    for k in range(120): j = g.randint(4, 30); i = g.randint(12, nx - 12); p = V(vs[j * (nx + 1) + i]) + V((0, -1.6, 0)); s = g.uniform(.8, 1.5); q_ = s / 1.95; box(tuple(p), (s, s, q_ * 1.3), lm, bevel=.05, parent=e); [box(tuple(p + V((0, 0, q_ * d))), (s * 1.3, s * 1.3, q_ * .24), cp, bevel=0, parent=e) for d in (-.72, .72)]; [box(tuple(p + V((sx * s * .52, -s * .52, 0))), (s * .13, s * .13, q_ * 1.3), cp, bevel=0, parent=e) for sx in (-1, 0, 1)]; o = VW._sphere(tuple(p), (s * 3.4, s * 3.4, q_ * 3.4), gl, 16); link(o); o.parent = e; o.visible_shadow = False
    bl = lantern(col("blue"), "#40b0ff", 1.0); lantern(col("lamp"), "#ffd060", 1.0)
    e = col("skiff"); hull((0, 0, 0), 0, .42, "#f0e8d8", e); cyl((3.6, 0, 1.4), (3.6, 0, 6.0), .1, .08, dk, 8, e); lantern(e, "#40b0ff", .9, (3.6, 0, 5.9))
    e = col("sandwich"); [box((0, 0, z), (1.7, 1.3, h), M(c, var=.05), rot=r_, bevel=.1, parent=e) for z, h, c, r_ in ((0, .3, "#e8b870", 0), (.22, .1, "#58b848", 5), (.34, .12, "#ff5a4a", -4), (.46, .1, "#ffd23a", 7), (.68, .32, "#e8b870", 0))]
    e = col("towel"); tw = rough(M("#ffffff", var=.03), 8, .8); box((0, 0, 0), (1.5, 1.5, 1.2), tw, bevel=.2, parent=e); box((.2, -.8, -.8), (1.0, .14, 1.4), tw, bevel=.05, parent=e); [box((0, 0, z), (1.54, 1.54, .16), M("#ff7a5c"), bevel=.1, parent=e) for z in (-.3, .3)]
    e = col("glove"); gm = rough(M("#e8483a", var=.05), 8, .4); q = VW._sphere((0, 0, 0), (.95, .9, .95), gm, 24); link(q); q.parent = e; [(lambda q: (link(q), setattr(q, "parent", e)))(VW._sphere((x, -.1, z), (.3, .32, .45), gm, 16)) for x, z in ((-.6, -.95), (-.2, -1.1), (.22, -1.1), (.62, -.95))]; q = VW._sphere((1.0, 0, -.1), (.42, .3, .3), gm, 16); link(q); q.parent = e; cyl((0, 0, .7), (0, 0, 1.15), .72, .78, M("#fff2d8"), 20, e)
    e = col("sailors"); wmt = seamat("#1878a8", "#6fd8ff", sc_=(.9, .9, .3), th=.6, emit=.35, name="bodyw"); ey = M("#eafcff", emit=2.0, fogon=False)
    for k, (x, y) in enumerate(((-7, 6), (6.6, 7), (-12.5, 11), (12.5, 12), (-3.6, 13), (4, 15), (-17, 18), (17, 19))): [box((x + dx, y, z), sz, wmt, bevel=.12, parent=e) for dx, z, sz in ((0, 3, (2, 1, 2)), (0, 4.7, (1.25, 1.2, 1.25)), (-.5, 1, (.95, 1, 2)), (.5, 1, (.95, 1, 2)), (-1.5, 3, (.95, 1, 2)), (1.5, 3.9, (.95, 1.0, 2.0)))]; [box((x + sx * .27, y - .62, 4.8), (.17, .06, .3), ey, bevel=0, parent=e) for sx in (-1, 1)]; lantern(e, "#ffd060", 1.0, (x + 1.5, y - .4, 5.9))
    e = col("rain"); rm = powers.mat("#dffaff", .7, alpha=.55); rv = []; rf = []
    for k in range(420): x, y, z = g.uniform(-14, 14), g.uniform(-2, 34), g.uniform(0, 26); q = len(rv); l = g.uniform(.7, 1.5); rv += [(x, y, z), (x + .035, y, z), (x + .035 - .22 * l, y, z - l), (x - .22 * l, y, z - l)]; rf.append((q, q + 1, q + 2, q + 3))
    o = mesh(rv, rf, rm, parent=e)
    e = col("drips"); dm = water(); [(lambda o: (link(o), setattr(o, "location", (g.uniform(-.9, .9), g.uniform(-.8, .5), g.uniform(-2.6, .6)))))((lambda q: (setattr(q, "parent", e), q)[1])(VW._sphere((0, 0, 0), (g.uniform(.05, .15),) * 3, dm, 16))) for k in range(26)]
VW.build_props = build_props
