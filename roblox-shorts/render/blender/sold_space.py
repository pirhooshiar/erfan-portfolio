"""Mikey sold the Earth, part two of the world: Zorb, the school that gets towed (set "ztow"), his ship (set "zship"), the props. X keys start with z_ so they never clash with another film."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector as V
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sold_world, real_sets as RS, film as F, cast, toon_look as TL, cine_look, villain_world as VW
from film import M, box, cyl, blob, mesh, light, text
from sold_world import P_
X = VW.X; KX, KS = 2200, 2500; C, SN, PI = math.cos, math.sin, math.pi; rad = math.radians
# ---------------------------------------------------------------- Zorb: a big round boss with three eyes, one brow, a crown that is too small, a cape and a belly
ZSK = "#5fd63a"
cast.CAST["zorb"] = P_(ZSK, kind="jacket", cloth="#6a1fa8", tee="#ff8a1e", trim="#ffd23a", ink="#ffd23a", legs="#3a1470", shoe="#ffb81e", sole="#fff2d0", bands=((.60, .66, "#ffd23a"),)); VW.SCALE["zorb"] = 1.42
def zface(kind):
    f = cast.tex("zorb_" + kind.replace("+", "_"))
    if os.path.exists(f): return f
    base, *mods = kind.split("+"); tk = "t" in mods; N = 1400; K = (10, 14, 8); im = Image.new("RGB", (N, N), cast.rgb(ZSK)[:3]); d = ImageDraw.Draw(im); cv = TL._curve
    def ink(q, w):
        c = cv(q, 26); n = len(c)
        for i, (x, y) in enumerate(c): r = N * w * (.45 + .55 * SN(PI * i / (n - 1))) / 2; d.ellipse((x * N - r, y * N - r, x * N + r, y * N + r), fill=K)
    def eye(x, y, r, pu, lid=0.0, tilt=0.0, low=0.0, look=(0, 0)):
        q = lambda k, dx=0, dy=0: [((x + dx + r * k * C(a)) * N, (y + dy + r * 1.06 * k * SN(a)) * N) for a in [2 * PI * i / 64 for i in range(64)]]; d.polygon(q(1.20, 0, .004), fill=K); ma = Image.new("L", (N, N), 0); e = ImageDraw.Draw(ma); e.polygon(q(1), fill=255); wh = Image.new("RGB", (N, N), (244, 248, 240)); w = ImageDraw.Draw(wh); px, py = x + look[0] * r, y + look[1] * r + (lid - low) * r * .5
        w.ellipse(((px - pu * 1.7) * N, (py - pu * 1.7) * N, (px + pu * 1.7) * N, (py + pu * 1.7) * N), fill=(232, 70, 30)); w.ellipse(((px - pu) * N, (py - pu) * N, (px + pu) * N, (py + pu) * N), fill=K); w.ellipse(((px - pu * .6) * N, (py - pu * .8) * N, (px - pu * .1) * N, (py - pu * .3) * N), fill=(255, 255, 255)); dk = tuple(int(v * .72) for v in cast.rgb(ZSK)[:3])
        if lid: yy = y - r * 1.06 + 2.12 * r * lid; w.polygon([((x - r * 1.3) * N, 0), ((x + r * 1.3) * N, 0), ((x + r * 1.3) * N, (yy + tilt) * N), ((x - r * 1.3) * N, (yy - tilt) * N)], fill=dk); w.line([((x - r * 1.3) * N, (yy - tilt) * N), ((x + r * 1.3) * N, (yy + tilt) * N)], fill=K, width=int(N * .017))
        if low: yy = y + r * 1.06 - 2.12 * r * low; w.polygon([((x - r * 1.3) * N, N), ((x + r * 1.3) * N, N), ((x + r * 1.3) * N, yy * N), ((x - r * 1.3) * N, yy * N)], fill=dk); w.line([((x - r * 1.3) * N, yy * N), ((x + r * 1.3) * N, yy * N)], fill=K, width=int(N * .014))
        im.paste(wh, None, ma)
    big, small, pu, lid, tilt, low, look = dict(evil=(.112, .078, .024, .30, .020, .16, (0, 0)), laugh=(.108, .074, .020, .16, .012, .30, (0, 0)), shout=(.122, .086, .020, .16, .030, 0, (0, 0)), angry=(.112, .078, .020, .34, .036, 0, (0, 0)), panic=(.132, .096, .012, 0, 0, 0, (0, 0)), happy=(.120, .084, .040, 0, 0, .12, (0, 0)), hmm=(.110, .074, .026, .34, -.010, 0, (.30, -.25)), read=(.112, .078, .024, .30, 0, 0, (0, .40)), sad=(.116, .080, .036, .12, -.034, 0, (0, .15)), neutral=(.110, .076, .024, .30, 0, 0, (0, 0)))[base]
    for m in (-1, 1): eye(.5 + m * .205, .445, small, pu * .85, lid, tilt * -m, low, look)
    eye(.5, .350, big, pu * 1.25, lid, 0, low, look)
    b = dict(evil=((.24, .265), (.38, .235), (.5, .268), (.62, .235), (.76, .265)), angry=((.24, .275), (.38, .255), (.5, .315), (.62, .255), (.76, .275)), shout=((.24, .245), (.38, .225), (.5, .285), (.62, .225), (.76, .245)), hmm=((.24, .275), (.38, .245), (.5, .230), (.62, .175), (.76, .205)), panic=((.24, .245), (.38, .175), (.5, .165), (.62, .175), (.76, .245)), sad=((.24, .305), (.38, .225), (.5, .195), (.62, .225), (.76, .305))).get(base, ((.24, .255), (.38, .205), (.5, .200), (.62, .205), (.76, .255))); ink(b, .062)
    def mouth(q, teeth=(), fang=(), tongue=None):
        c = cv(q, 40, True); ma = Image.new("L", (N, N), 0); ImageDraw.Draw(ma).polygon([(x * N, y * N) for x, y in c], fill=255); d.polygon([(x * N, y * N) for x, y in c], fill=K); inn = Image.new("RGB", (N, N), (58, 12, 40)); e = ImageDraw.Draw(inn)
        if tongue: x, y, a, b_ = tongue; e.ellipse(((x - a) * N, (y - b_) * N, (x + a) * N, (y + b_) * N), fill=(214, 84, 150))
        for t in teeth: e.polygon([(x * N, y * N) for x, y in t], fill=(250, 250, 236)); e.line([(x * N, y * N) for x, y in list(t) + [t[0]]], fill=K, width=int(N * .006))
        im.paste(inn, None, ma); [d.ellipse((x * N - 9, y * N - 9, x * N + 9, y * N + 9), fill=K) for x, y in c]
        for x, y, h in fang: d.polygon([((x - .026) * N, y * N), ((x + .026) * N, y * N), (x * N, (y - h) * N)], fill=(250, 250, 236)); d.line([((x - .026) * N, y * N), (x * N, (y - h) * N), ((x + .026) * N, y * N)], fill=K, width=int(N * .009))
    T_ = lambda y, h, xs: [((x, y), (x + .07, y), (x + .035, y + h)) for x in xs]
    if base in ("shout", "panic") or (base in ("angry", "sad", "hmm", "read", "neutral") and tk):
        o = .055 if tk else 0; o = o if base in ("shout", "panic") else .11; mouth([(.32, .655), (.42, .625), (.5, .640), (.58, .625), (.68, .655), (.70, .76 - o * .6), (.62, .880 - o), (.5, .895 - o), (.38, .880 - o), (.30, .76 - o * .6)], T_(.615, .085, (.33, .43, .50, .60)), ((.40, .895 - o, .06), (.60, .895 - o, .06)), (.5, .900 - o, .12, .055))
    elif base in ("evil", "laugh", "happy"):
        o = -.05 if tk or base == "evil" else .02; mouth([(.24, .620), (.36, .655), (.5, .665), (.64, .655), (.76, .620), (.72, .74 + o * .6), (.62, .815 + o), (.5, .835 + o), (.38, .815 + o), (.28, .74 + o * .6)], [((x, .60), (x + .066, .60), (x + .060, .715), (x + .006, .715)) for x in (.265, .335, .402, .469, .536, .603, .670)] if base == "evil" else T_(.63, .070, (.29, .43, .50, .64)), (), None if base == "evil" else (.5, .845 + o, .13, .06))
    elif base == "angry": ink([(.32, .790), (.40, .700), (.5, .680), (.60, .700), (.68, .790)], .034); mouth([(.34, .770), (.42, .715), (.5, .700), (.58, .715), (.66, .770), (.58, .775), (.5, .765), (.42, .775)], [((x, .69), (x + .05, .69), (x + .05, .79), (x, .79)) for x in (.35, .40, .45, .50, .55, .60)])
    elif base == "sad": ink([(.34, .790), (.42, .720), (.5, .705), (.58, .720), (.66, .790)], .034)
    else: ink([(.34, .725), (.45, .745), (.56, .735), (.68, .690)], .034); mouth([(.36, .735), (.42, .745), (.40, .748)], (), ((.40, .752, .055), (.60, .742, .055)))
    for x, y, r in ((.16, .60, .020), (.13, .68, .012), (.20, .69, .010), (.84, .60, .018), (.875, .67, .012), (.80, .68, .011)): d.ellipse(((x - r) * N, (y - r) * N, (x + r) * N, (y + r) * N), fill=tuple(int(v * .78) for v in cast.rgb(ZSK)[:3]))
    im.save(f); return f
_bf = cast.block_face
def block_face(kind="smile"): return zface(kind) if cast.LOOK.get("skin") == ZSK else _bf(kind)
cast.block_face = block_face
ZFACES = ("evil", "evil+t", "laugh", "laugh+t", "shout", "shout+t", "angry", "angry+t", "panic", "panic+t", "happy", "happy+t", "hmm", "hmm+t", "read", "sad", "sad+t")
_dress = VW.dress
def tread(r, c, k=1.0):  # a dark sole under each foot: a sitting character shows it to the camera
    m = cast.mat("tread_" + r.who, c, rough=.8); before = set(bpy.data.objects)
    for e, x in ((r.lL, .52), (r.lR, -.52)): cast.hang(cast.limbbox((x, -.28, -.01), (1.0, 1.60, .05), m, .02), e, (math.copysign(.5, x), 0, 2)); [cast.hang(cast.limbbox((x, y, -.045), (.78, .13, .05), cast.mat("tread2_" + r.who, "#f2ead8", rough=.8), .01), e, (math.copysign(.5, x), 0, 2)) for y in (-.80, -.52, -.24, .04, .30)]
    r.objs += [o for o in bpy.data.objects if o not in before]
def dress(r):
    _dress(r)
    if r.who in ("mikey", "zorb"): tread(r, "#e0662a" if r.who == "mikey" else "#5a2a9a")
    if r.who != "zorb": return
    TL.finish(r); r.hair.hide_render = r.hair.hide_viewport = True; r.hair in r.objs and r.objs.remove(r.hair); r.neck.scale = (1.52, 1.42, 1.42); before = set(bpy.data.objects); B, NK, HP = (0, 0, 2), (0, 0, 4.02), (0, 0, 4.97); m = lambda n, c, **k: cast.mat("z" + n, c, **k); gold = m("gold", "#ffc02a", rough=.25, metal=.55, glow=.12); gem = m("gem", "#ff2a5a", rough=.15, glow=.5); sk = m("skin", ZSK, rough=.7, glow=.05); org = m("shirt", "#ff8a1e", rough=.75, glow=.05)
    sph = lambda p, s, mt, seg=28: VW._sphere(p, s, mt, seg)
    cast.hang(sph((0, -.18, 2.95), (.97, .62, .92), org, 40), r.body, B); [cast.hang(sph((0, -.18 - .62 * math.sqrt(max(0, 1 - ((z - 2.95) / .92) ** 2)), z), (.075, .05, .075), gold, 14), r.body, B) for z in (3.35, 3.02, 2.68)]
    [cast.hang(o, r.body, B) for o in VW.cape_mesh("#e0186a", .10, 3.3, 1.12, name="zcape", collar="#ffb81e")]
    for q in (-1, 1): cast.hang(sph((q * 1.5, 0, 4.03), (.62, .62, .20), gold, 28), r.body, B)
    # the crown: a gold band with five points, too small for the head, worn at an angle
    n = 60; vs = []; R0 = .33; top = lambda a: .20 + .17 * (1 - abs(((a / (2 * PI) * 6) % 1) * 2 - 1))
    for i in range(n): a = 2 * PI * i / n; vs += [(R0 * SN(a), -R0 * C(a), 0), (R0 * 1.12 * SN(a), -R0 * 1.12 * C(a), top(a))]
    cr = cast.obj("crown", vs, [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)], [gold], smooth=False); s = cr.modifiers.new("s", "SOLIDIFY"); s.thickness = .05; cr.rotation_euler = (rad(-4), rad(9), 0); cr.location = (.06, -.02, 5.25); cast.hang(cr, r.neck, NK)
    for i in range(6): a = 2 * PI * i / 6; o = sph((.06 + R0 * 1.08 * SN(a), -.02 - R0 * 1.08 * C(a), 5.34 - .05 * SN(a)), (.05, .05, .05), gem, 12); cast.hang(o, r.neck, NK)
    glow = m("ball", "#ffef5a", emit="#ffe02a", es=1.6)
    for q in (-1, 1):  # two wobbly feelers with glowing ends, ear fins
        P = [V((q * .44, .02, 5.12)), V((q * .62, .02, 5.42)), V((q * .84, -.02, 5.58)), V((q * 1.02, -.04, 5.52))]; F.CUR[0] = "ztmp"
        for a, b in zip(P, P[1:]): o = cyl(a, b, .05, .045, sk, 12); VW.sc.collection.objects.link(o) if o.name not in VW.sc.collection.objects else 0; F.COL["ztmp"].objects.unlink(o); cast.hang(o, r.hairp, HP); cast.hang(sph(b, (.05,) * 3, sk, 12), r.hairp, HP)
        F.CUR[0] = None; cast.hang(sph(P[-1], (.115,) * 3, glow, 18), r.hairp, HP); cast.hang(sph((q * .66, .06, 4.62), (.13, .07, .19), sk, 18), r.neck, NK)
    r.objs += [o for o in bpy.data.objects if o not in before]
VW.dress = dress
# ---------------------------------------------------------------- small builders
def lathe(prof, m, n=72, parent=None, loc=(0, 0, 0), smooth=True):  # (radius, height) points turned round the z axis
    vs = [(r * C(2 * PI * i / n), r * SN(2 * PI * i / n), z) for r, z in prof for i in range(n)]; fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]; return mesh(vs, fs, m, smooth, loc, parent)
def tube(pts, r, m, parent=None, k=16):  # a round bar through points
    c = [V((a, b, z)) for (a, b), (z, _) in zip(TL._curve([p[:2] for p in pts], 8), TL._curve([(p[2], 0) for p in pts], 8))]; n = len(c); vs = []; u = None
    for i in range(n):
        d = (c[min(n - 1, i + 1)] - c[max(0, i - 1)]).normalized(); u = (u - d * u.dot(d)).normalized() if u else d.orthogonal().normalized(); w = d.cross(u); vs += [c[i] + (u * C(2 * PI * j / k) + w * SN(2 * PI * j / k)) * r for j in range(k)]
    return mesh(vs, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)] + [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))], m, True, parent=parent)
def ring(R0, r, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, sc=(1, 1, 1), n=40, k=14):
    vs = [((R0 + r * C(2 * PI * j / k)) * C(2 * PI * i / n) * sc[0], (R0 + r * C(2 * PI * j / k)) * SN(2 * PI * i / n) * sc[1], r * SN(2 * PI * j / k) * sc[2]) for i in range(n) for j in range(k)]; o = mesh(vs, [(i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j, i * k + j)[::-1] for i in range(n) for j in range(k)], m, True, loc, parent); o.rotation_euler = rot; return o
def E(n, loc=(0, 0, 0), parent=None): e = F.empty(n, loc, parent); F.link(e); X[n] = e; return e
def picture(name, im, w, h, parent=None, loc=(0, 0, 0), glow=.0):  # a flat picture that faces -y
    f = RS.save(name, np.asarray(im.convert("RGB"), np.float32)); m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f, check_existing=True); b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .9; t.links.new(i.outputs[0], b.inputs["Base Color"]); t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    o = mesh([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], m, loc=loc, parent=parent); uv = o.data.uv_layers.new(); [setattr(uv.data[k], "uv", p) for k, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; return o
FT = lambda z: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", z)
def horse(d, x, y, s, c=(40, 70, 190), w=12):  # how Mikey signs things
    L = lambda *q: d.line([(x + a * s, y + b * s) for a, b in q], fill=c, width=w, joint="curve"); d.ellipse((x - .50 * s, y - .16 * s, x + .30 * s, y + .22 * s), outline=c, width=w); [L((a, .16), (a + k, .56)) for a, k in ((-.40, -.05), (-.24, .05), (.06, -.05), (.20, .06))]; L((.20, -.08), (.42, -.50)); L((.04, -.14), (.26, -.56)); d.ellipse((x + .24 * s, y - .70 * s, x + .74 * s, y - .40 * s), outline=c, width=w); L((.30, -.68), (.27, -.86), (.40, -.70)); [L((.06 + .05 * i, -.20 - .09 * i), (-.06 + .05 * i, -.26 - .09 * i)) for i in range(4)]; L((-.48, -.02), (-.68, -.14), (-.72, .16)); d.ellipse((x + .42 * s, y - .61 * s, x + .48 * s, y - .55 * s), fill=c); d.arc((x + .50 * s, y - .60 * s, x + .70 * s, y - .44 * s), 20, 150, fill=c, width=max(4, w - 4))
def contract(lines, big):
    W, H = 900, 1160; im = Image.new("RGB", (W, H), (255, 246, 214)); d = ImageDraw.Draw(im); d.rectangle((24, 24, W - 24, H - 24), outline=(106, 31, 168), width=12); d.text((W / 2, 108), big, font=FT(104), anchor="mm", fill=(106, 31, 168)); y = 230
    for s, z, c in lines: d.text((W / 2, y), s, font=FT(z), anchor="mm", fill=c); y += z * 1.22
    d.line((90, 1040, W - 90, 1040), fill=(60, 50, 60), width=6); d.text((90, 1084), "signed", font=FT(40), anchor="lm", fill=(120, 105, 110)); horse(d, W * .50, 850, 330, w=17); return im
# ---------------------------------------------------------------- props (each one its own hidden collection, shown with use())
_props = VW.build_props
def build_props():
    _props(); RD, INK = (190, 10, 30), (26, 14, 34)
    def new(n): F.CUR[0] = n; return E(n, (0, 0, -80))
    P = new("zpaper"); picture("zpap1", contract([("ONE PLANET", 84, INK), ("(EARTH)", 84, INK), ("for 1 sandwich", 86, RD)], "SOLD!"), 1.55, 2.0, P); box((0, .03, 0), (1.55, .03, 2.0), M("#f6e8c0"), bevel=0, parent=P)
    P = new("zpaper2"); picture("zpap2", contract([("ONE", 84, INK), ("SPACESHIP", 100, INK), ("for 1/2 sandwich", 82, RD)], "SOLD!"), 1.55, 2.0, P); box((0, .03, 0), (1.55, .03, 2.0), M("#f6e8c0"), bevel=0, parent=P)
    P = new("zhalf"); cr, inn, ch, ham, gr = RS.solid("zcrust", "#a8662a", .8, size=.6), RS.solid("zbread", "#f2d8a0", .9, size=.5), RS.solid("zcheese", "#ffb51c", .35), RS.solid("zham", "#e08a7e", .5, size=.4), RS.solid("zleaf", "#5fb83a", .5, size=.4)
    bite = [(.30 - .17 * SN(a) + dx, .36 + .16 * C(a) + dy) for dx, dy in ((.18, -.16), (0, 0), (-.18, .16)) for a in (rad(35), rad(85), rad(135), rad(185))]
    def tri(k, z0, z1, m):  # half a sandwich, cut corner to corner, with bites out of one side
        q = [(-1.0, -.42), (1.0, -.42)] + bite + [(-.12, .66)]; q = [(x * k, y * k) for x, y in q]; n = len(q); o = mesh([(x, y, z) for z in (z0, z1) for x, y in q], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, parent=P); b = o.modifiers.new("b", "BEVEL"); b.width = .03; b.segments = 2; b.limit_method = "ANGLE"
    for z in (-.10, .42): tri(1.0, z + .03, z + .17, cr); tri(.93, z, z + .20, inn)
    tri(1.05, .10, .16, gr); tri(.98, .16, .27, ham); tri(1.06, .27, .37, ch); tri(1.03, .37, .43, ch)
    for x, h in ((-.62, .34), (-.05, .50), (.5, .28)): box((x, -.47, .36 - h / 2), (.22, .05, h), ch, bevel=.02, parent=P)
    P = new("zkeys"); g = M("#ffc02a", rough=.25, metal=.6); ring(.34, .05, g, (0, 0, .3), (PI / 2, 0, 0), P)
    for a, l in ((-.42, 1.0), (.0, 1.15), (.4, .95)): e = F.empty("k", (0, 0, 0), P); F.link(e); e.rotation_euler = (0, a, 0); ring(.17, .05, g, (0, 0, -.16), (PI / 2, 0, 0), e); box((0, 0, -.33 - l / 2), (.09, .07, l), g, bevel=.02, parent=e); [box((.09, 0, -.33 - l + q), (.16, .06, .09), g, bevel=.01, parent=e) for q in (.08, .26)]
    blob((.52, 0, -.2), .24, M("#3aa0ff", rough=.4), 3, P, .02, 3); ring(.36, .035, M("#ff5a8a", rough=.4), (.52, 0, -.2), (.5, .3, 0), P, (1, 1, .5))  # the key ring is a little planet
    P = new("zhat"); w = M("#fffdf6", rough=.8, var=.03); cyl((0, 0, 0), (0, 0, .48), .60, .62, w, 40, P); [blob((.36 * C(a), .34 * SN(a), .70), (.40, .40, .36), w, i, P, .04, 3) for i, a in enumerate([2 * PI * k / 6 for k in range(6)])]; blob((0, 0, .86), (.46, .46, .34), w, 9, P, .04, 3)
    P = new("zbowl"); lathe([(0, 0), (.38, 0), (.42, .06), (.72, .40), (.86, .62), (.80, .62), (.66, .42), (0, .36)], M("#e8283a", rough=.3), 48, P); ring(.83, .035, M("#fff4d8"), (0, 0, .62), (0, 0, 0), P); nd = M("#ffd65a", rough=.6); rn = random.Random(4)
    for i in range(16): a = rn.uniform(0, 6.3); q = rn.uniform(.15, .55); ring(rn.uniform(.16, .30), .045, nd, (q * C(a) * .8, q * SN(a) * .8, .60 + rn.uniform(0, .16)), (rn.uniform(-.5, .5), rn.uniform(-.5, .5), 0), P, n=20, k=8)
    [cyl((x, -.1, .55), (x + .75, .1, 1.35), .035, .045, M("#7a3a1a"), 10, P) for x in (.30, .46)]
    P = new("ztoast"); bl = M("#2a1c18", rough=.95, var=.3); box((0, 0, 0), (1.0, .24, 1.0), bl, bevel=.12, parent=P); [blob((x, 0, .50), (.30, .12, .20), bl, 2, P, .05, 2) for x in (-.24, .24)]
    P = new("zstamp"); box((0, 0, 0), (.9, .7, .22), M("#ff2a4a", rough=.4), bevel=.05, parent=P); cyl((0, 0, .1), (0, 0, .62), .13, .11, M("#7a3a1a", rough=.4), 20, P); blob((0, 0, .80), .24, M("#7a3a1a", rough=.4), 1, P, 0, 3)
    F.CUR[0] = None
VW.build_props = build_props
# ---------------------------------------------------------------- the ships
def saucer(n, loc, hull, hull2, trim, dome_c, sign_t, sign_c, ink, lights):
    P = E(n, loc); h1, h2, tr = M(hull, rough=.3, metal=.25, var=.05), M(hull2, rough=.35, metal=.25, var=.05), M(trim, rough=.25, metal=.5, var=.04); lathe([(0, -4.2), (4.4, -4.2), (5.0, -3.6), (8.0, -2.4)], h2, 72, P); lathe([(8.0, -2.4), (15.2, -.55), (16.0, 0)], h1, 72, P); lathe([(16.0, 0), (15.2, .60), (9.0, 2.2), (6.6, 2.7)], h1, 72, P); ring(15.9, .42, tr, (0, 0, 0), (0, 0, 0), P, n=96); ring(6.7, .34, tr, (0, 0, 2.75), (0, 0, 0), P, n=64); ring(8.0, .28, tr, (0, 0, -2.4), (0, 0, 0), P, n=64)
    L = []
    for i in range(20): a = 2 * PI * i / 20; o = blob((12.0 * C(a), 12.0 * SN(a), -1.62), (.62, .62, .40), RS.glow(f"zl{n}{i}", lights[i % len(lights)], 2.2), 1, P, 0, 2); L.append(o); o.visible_shadow = False
    F.wm if 0 else VW.wm(lambda t: [setattr(o, "scale", ((1.25 if (int(t * 6) + i) % 4 == 0 else .9),) * 3) for i, o in enumerate(L)])
    if dome_c: d = blob((0, 0, 2.6), (6.0, 6.0, 5.0), M(dome_c, rough=.08, var=.02), 1, P, 0, 4)
    for q in (0, 1): a = PI * q; b = F.empty("sg", (0, 0, 0), P); F.link(b); b.rotation_euler = (0, 0, a); box((0, -12.6, 2.9), (13.0, .4, 3.0), M(sign_c, rough=.5, var=.02), (rad(-14), 0, 0), .2, b); s = text(sign_t, (0, -12.90, 2.95), 2.15 if len(sign_t) < 9 else 1.72, M(ink, var=0), (90 - 14, 0, 0), .06); s.parent = b
    return P
def build_tow():
    """The schoolyard on a lump of ground that a hook can lift: ground (z_gnd) and clouds (z_cl) move, the yard (z_isl), the hook with its chain (z_hook) and the ship (z_ship) each have their own handle"""
    F.CUR[0] = "ztow"; random.seed(5); GR = M("#5aa838", var=.14, scale=.5, rough=.95); BR, T, GL = M("#d8593a", kind="brick", var=.08), M("#fff4dc", var=.03), M("#58c0f0", rough=.15, var=.05); DT, DT2 = M("#8a4a22", var=.25, scale=.6, rough=1), M("#5e3016", var=.25, rough=1); BL = M("#1f62e0", rough=.45, var=.06)
    I = E("z_isl", (KX, 0, 0)); n = 56; rr = lambda i, k: (15.5 + 1.2 * SN(i * 1.7) + .8 * SN(i * 3.1 + k)) * (1 - .11 * k) * (1 - .03 * k * k)
    lv = [(0, 0), (.02, -.9), (.6, -2.0), (1.6, -4.0), (2.6, -6.2), (3.8, -8.6)]; ptz = lambda i, k, z: ((rr(i % n, k) * C(2 * PI * i / n)), 2 + rr(i % n, k) * .92 * SN(2 * PI * i / n), z + (random.uniform(-.5, .5) if k > .5 else 0)); rows = [[ptz(i, k, z) for i in range(n)] for k, z in lv]
    for j in range(5): mesh([p for q in rows[j:j + 2] for p in q], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], GR if j == 0 else DT if j < 3 else DT2, parent=I)
    mesh(rows[0], [tuple(range(n))], GR, parent=I); mesh(rows[-1], [tuple(range(n))[::-1]], DT2, parent=I)
    for i in range(26): a = random.uniform(0, 6.3); k = random.uniform(.8, 3.2); r = 15.5 * (1 - .16 * k); z = -1.6 * k - .8; blob((r * C(a), 2 + r * .92 * SN(a), z), random.uniform(.5, 1.5), DT if i % 3 else M("#9a9aa6", var=.1), i, I, .3, 2)
    for i in range(12): a = 2 * PI * i / 12 + .2; r = 10.5; tube([(r * C(a), 2 + r * SN(a), -5.4), (r * C(a) * 1.04, 2 + r * SN(a) * 1.04, -7.6), (r * C(a) * .94, 2 + r * SN(a) * .94, -9.6 - i % 3)], .16, M("#6a3c1c", var=.2), I)
    pp = M("#ff9a2a", rough=.3); cyl((7, -9.0, -3.2), (7, -12.6, -3.2), .42, .42, pp, 20, I); cyl((7, -12.3, -3.2), (7, -12.8, -3.2), .56, .56, pp, 20, I)  # a snapped pipe
    box((0, -4.6, .03), (4.6, 13.5, .06), M("#ffe0a0", var=.08), bevel=0, parent=I)
    # the school: brick, white trim, blue doors, a clock, a bell tower that the hook grabs
    box((0, 8.5, 5.0), (21, 7, 10), BR, bevel=0, parent=I); box((0, 8.5, 10.15), (22, 8, .6), T, parent=I); box((0, 4.94, 4.9), (21.2, .3, .35), T, parent=I); box((0, 8.5, .35), (21.3, 7.3, .7), M("#b8b0a8", var=.08), parent=I)
    for x in (-8.6, -5.4, 5.4, 8.6):
        for z in (2.7, 7.4): box((x, 4.95, z), (2.5, .22, 3.1), T, parent=I); box((x, 4.84, z), (2.05, .14, 2.65), GL, bevel=0, parent=I); box((x, 4.76, z), (.12, .12, 2.65), T, bevel=0, parent=I); box((x, 4.76, z), (2.05, .12, .12), T, bevel=0, parent=I); box((x, 4.7, z - 1.62), (2.7, .5, .18), T, parent=I)
    for x in (-8.6, -5.4, 5.4, 8.6): box((x, 4.4, .75), (2.6, .8, .6), M("#ffffff"), parent=I); [blob((x + q, 4.2, 1.2), .27, M(c, var=.05), 1, I, .1, 2) for q, c in ((-.9, "#ff3a6a"), (-.3, "#ffd23a"), (.3, "#ff3a6a"), (.9, "#ffd23a"))]
    box((0, 4.75, 2.9), (4.6, .5, 5.8), T, parent=I); [box((s * .98, 4.45, 2.55), (1.86, .2, 5.1), BL, parent=I) for s in (-1, 1)]; [box((s * .98, 4.33, 3.6), (1.1, .1, 1.5), GL, bevel=0, parent=I) for s in (-1, 1)]; [box((s * .25, 4.28, 2.4), (.1, .2, .8), M("#ffc83a", rough=.3, metal=.5), parent=I) for s in (-1, 1)]
    [box((0, 3.9 - q * .8, .5 - q * .17), (6.0 + q, 1.0, .34), T, parent=I) for q in (0, 1, 2)]
    box((0, 4.72, 7.35), (7.0, .3, 1.7), M("#1f4fb8", var=.04), parent=I); s = text("SCHOOL", (0, 4.52, 7.35), 1.25, M("#ffffff", var=0), ext=.05); s.parent = I
    box((0, 8.0, 12.2), (4.2, 4.2, 4.0), BR, bevel=0, parent=I); box((0, 8.0, 14.35), (4.9, 4.9, .4), T, parent=I); cyl((0, 5.9, 12.4), (0, 5.7, 12.4), 1.35, 1.35, T, 36, I); cyl((0, 5.7, 12.4), (0, 5.64, 12.4), 1.15, 1.15, M("#fffdf0"), 36, I); box((0, 5.6, 12.8), (.12, .06, .85), M("#1c1a22"), bevel=0, parent=I); box((.3, 5.6, 12.4), (.65, .06, .12), M("#1c1a22"), bevel=0, parent=I)
    ring(1.15, .30, M("#d8dce6", rough=.25, metal=.6), (0, 8.0, 15.4), (PI / 2, 0, 0), I)
    for x, y, q, c in ((-11.8, -1.5, 1.0, "#3f9a34"), (11.6, 1.5, 1.1, "#4aa83a"), (-12.4, 6.5, .9, "#4aa83a")): cyl((x, y, 0), (x, y, 3.2 * q), .42 * q, .30 * q, M("#8a5428", var=.15), 14, I, .1, 3); [blob((x + a, y + b, z * q), r * q, M(c, var=.2), i + int(x), I, .22, 3) for i, (a, b, z, r) in enumerate(((0, 0, 4.7, 1.8), (-1.0, -.4, 4.0, 1.25), (1.1, .1, 4.2, 1.3), (.2, -.5, 5.7, 1.2)))]
    [blob((x, 4.1, .75), (1.0, .8, .85), M("#3f9a34", var=.2), int(x * 3) % 9, I, .25, 2) for x in (-3.6, 3.6, -10.6, 10.6)]
    cyl((9.6, -3.5, 0), (9.6, -3.5, 9.5), .13, .09, M("#e8ecf2", metal=.4, rough=.3), 12, I); fl = mesh([(0, 0, .8), (3.0, 0, 0), (0, 0, -.8)], [(0, 1, 2)], M("#ff8a1e", var=.05), loc=(9.6, -3.5, 8.6), parent=I); VW.wm(lambda t: setattr(fl.rotation_euler, "z", rad(20 * SN(t * 4.3))))
    bus = F.empty("bus", (-9.6, -5.2, 0), I); F.link(bus); bus.rotation_euler = (0, 0, rad(16)); Y = M("#ffb400", rough=.35, var=.05); box((0, 0, 1.75), (6.4, 2.5, 2.4), Y, bevel=.25, parent=bus); box((3.6, 0, 1.2), (1.4, 2.3, 1.3), Y, bevel=.2, parent=bus); [box((x, -1.27, 2.2), (.95, .06, .9), GL, bevel=0, parent=bus) for x in (-2.3, -1.1, .1, 1.3, 2.4)]; box((0, -1.28, 1.25), (6.3, .06, .14), M("#1c1a22"), bevel=0, parent=bus); [cyl((x, -1.35, .55), (x, 1.35, .55), .55, .55, M("#22222a"), 24, bus) for x in (-2.0, 2.6)]
    ct = F.cat(5.0, -7.6, 0, 20, None); ct.parent = I; ct.location = (5.0, -7.6, 0); X["z_cat"] = ct  # Easter egg: the gray cat with the bandaid stays on the lawn the whole way up and down
    box((-5.4, -9.4, 1.0), (.18, .18, 2.0), T, parent=I); box((-5.4, -9.5, 2.2), (3.0, .16, 1.5), M("#fff4dc", var=.02), parent=I); s = text("SOLD", (-5.4, -9.62, 2.22), .98, M("#e01838", var=0), (90, 8, 0), .04); s.parent = I  # the estate agent's board
    # hook and chain
    H = E("z_hook", (KX, 8.0, 0)); hk = M("#ff5a14", rough=.25, metal=.2, var=.04); hz = M("#ffd21a", rough=.3, var=.03); tube([(0, 0, 21.0), (0, 0, 19.6), (.9, 0, 18.2), (1.35, 0, 16.6), (.5, 0, 15.1), (-.9, 0, 15.2), (-1.55, 0, 16.4), (-1.5, 0, 17.4)], .52, hk, H); lathe([(0, 1.1), (.05, 1.0), (.52, 0)], hk, 24, H, (-1.5, 0, 17.4)); box((0, 0, 21.4), (2.3, 1.3, 1.7), hz, bevel=.25, parent=H); [box((x, -.67, 21.4), (.34, .04, 1.6), M("#1c1a22"), (0, rad(24), 0), 0, H) for x in (-.65, .05, .75)]
    st = M("#c8d2e8", rough=.25, metal=.55, var=.04); a = ring(.95, .24, st, (0, 0, 23.0), (PI / 2, 0, 0), H, (1, 1.55, 1)); b = ring(.95, .24, st, (0, 0, 25.0), (PI / 2, 0, PI / 2), H, (1, 1.55, 1))
    for k in range(2, 22): o = F.inst(a if k % 2 == 0 else b, (0, 0, 23.0 + 2.05 * k)); o.rotation_euler = (a if k % 2 == 0 else b).rotation_euler; o.parent = H
    X["z_ship"] = saucer("z_ship", (KX, 8.0, 62), "#7a2ad0", "#4a1690", "#ffc02a", "#5af0e0", "ZORB TOWING", "#ffd21a", "#3a0a70", ("#ff3a8a", "#ffe02a", "#3affd0")); be = blob((0, 0, 8.2), (1.1, 1.1, 1.2), RS.glow("zbeac", "#ff7a14", 3.0), 1, X["z_ship"], 0, 3); cyl((0, 0, -4.2), (0, 0, -6.4), 2.6, 1.5, M("#ffd21a", rough=.3), 40, X["z_ship"])
    # the second ship: a flying bowl of soup
    S = E("z_soup", (KX, 0, -300)); red = M("#ff3a1e", rough=.25, var=.04); lathe([(0, -3.4), (3.4, -3.4), (3.7, -2.9), (7.2, -.4), (9.0, 2.6), (9.4, 3.2), (8.7, 3.2), (7.6, 1.6), (0, 1.4)], red, 72, S); ring(9.05, .36, M("#fff4d8", rough=.3), (0, 0, 3.2), (0, 0, 0), S, n=80); sp = M("#ffa01e", rough=.12, var=.10); cyl((0, 0, 2.3), (0, 0, 2.5), 8.5, 8.6, sp, 64, S); rn = random.Random(3)
    for i in range(22): a_ = rn.uniform(0, 6.3); q = rn.uniform(1, 7.6); blob((q * C(a_), q * SN(a_), 2.65), rn.uniform(.5, .95), M(("#ff6a2a", "#5fc83a", "#fff0b0")[i % 3], rough=.4), i, S, .08, 2)
    for i in range(16): a_ = 2 * PI * i / 16; o = blob((7.6 * C(a_), 7.6 * SN(a_), .15), (.5, .5, .5), RS.glow(f"zs{i}", ("#ffe02a", "#3affd0")[i % 2], 2.2), 1, S, 0, 2); o.visible_shadow = False
    box((0, -9.0, 1.6), (6.4, .4, 2.6), M("#fff4d8", emit=.6), (rad(14), 0, 0), .2, S); s = text("SOUP", (0, -9.28, 1.62), 2.1, M("#e01838", var=0), (90 + 14, 0, 0), .06); s.parent = S; [cyl((x * 4.4, y * 4.4, -2.4), (x * 5.6, y * 5.6, -6.2), .3, .22, M("#ffc02a", rough=.3, metal=.4), 16, S) for x, y in ((-1, -.5), (1, -.5), (0, 1))]; [cyl((x * 5.6, y * 5.6, -6.4), (x * 5.6, y * 5.6, -6.1), .9, .7, M("#ffc02a", rough=.3, metal=.4), 24, S) for x, y in ((-1, -.5), (1, -.5), (0, 1))]
    # far below: fields, roads, toy houses, and the hole where the school was
    G = E("z_gnd", (KX, 0, -.06)); mesh([(-420, -300, 0), (420, -300, 0), (420, 520, 0), (-420, 520, 0)], [(0, 1, 2, 3)], M("#64ac3c", var=.14, scale=.2, rough=.95), parent=G); cols = ("#8fd04a", "#ffd65a", "#46a83c", "#c8e05a", "#f0b03a", "#3a9a4a")
    for i in range(30): a = random.uniform(0, 6.3); q = random.uniform(62, 230); w, h = random.uniform(16, 38), random.uniform(14, 30); mesh([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], M(cols[i % 6], var=.1), loc=(q * C(a), q * SN(a), .25 + i * .03), parent=G).rotation_euler = (0, 0, random.uniform(0, 1.5))
    [box((x, 60, .22), (6, 700, .05), M("#8a8fa0"), bevel=0, parent=G) for x in (-34, 40)]; box((0, -24, .24), (700, 6, .05), M("#8a8fa0"), bevel=0, parent=G)
    for i in range(34):
        a = 2 * PI * i / 34 + random.uniform(-.06, .06); q = random.uniform(36, 72); x, y = q * C(a), q * SN(a) + 6
        if y < -14 and abs(x) < 26: continue  # (the cameras stand here)
        c = ("#ff8a6a", "#6ac0ff", "#ffd86a", "#fff0dc", "#b48aff")[i % 5]; box((x, y, 2.2), (5, 5, 4.4), M(c, var=.05), bevel=0, parent=G); mesh([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0), (0, -3, 2.8), (0, 3, 2.8)], [(0, 1, 4), (2, 3, 5), (1, 2, 5, 4), (3, 0, 4, 5)], M(("#c83a3a", "#3a5ac8", "#8a4a2a")[i % 3], var=.05), loc=(x, y, 4.4), parent=G); box((x, y - 2.55, 1.2), (1.1, .1, 2.3), T, bevel=0, parent=G)
        if i % 2: blob((x + 5.5, y - 1, 2.6), (2.0, 2.0, 2.4), M("#3f9a34", var=.2), i, G, .2, 2)
    ho = [(15.6 * C(2 * PI * i / 40) * (1 + .04 * SN(i * 2.3)), 2 + 14.6 * SN(2 * PI * i / 40) * (1 + .04 * SN(i * 3.1)), 0) for i in range(40)]; X["z_rim"] = mesh(ho, [tuple(range(40))], M("#6a3a1a", var=.3), parent=G); X["z_hole"] = mesh([(p[0] * .72, p[1] * .72, .03) for p in ho], [tuple(range(40))], M("#2a140a", var=.3), parent=G)
    K = E("z_cl", (KX, 0, 0))
    for i in range(16):
        s_ = random.uniform(16, 32); a = (-1) ** i * random.uniform(4, 60); me = mesh([(-s_, 0, -s_ * .42), (s_, 0, -s_ * .42), (s_, 0, s_ * .42), (-s_, 0, s_ * .42)], [(0, 1, 2, 3)], cine_look.cloud(i + 3), loc=(a, random.uniform(50, 130), -70 + i * 15), parent=K); at_ = me.data.attributes.new("cp", "FLOAT_VECTOR", "POINT"); at_.data.foreach_set("vector", [-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]); me.visible_shadow = False
    D = E("z_dust", (KX, 0, -200)); dm = M("#e0b080", rough=1, var=.1); X["z_dirt"] = [(blob((0, 0, 0), random.uniform(.25, .9), DT if i % 4 else dm, i, D, .3, 2), random.uniform(0, 6.3), random.uniform(9, 17), random.uniform(3, 12), random.uniform(0, 1)) for i in range(46)]
    F.CUR[0] = None
VW.SETS["ztow"] = build_tow
VW.MOOD["zday"] = dict(hor="#8fe0ff", top="#2c8ae0", amb=.90, sun=("#fff0cc", 4.2, (.30, .62, -.80)), fog=("#9fdcf8", 120, 620, .35), key=("#fff2e0", .45), rim=("#ffe2b8", 1.6)); VW.SETMOOD["ztow"] = "zday"
def tow(h=0.0, hook=0.0, drop=0.0, sw=0.0, clouds=0.0, ship=0.0):
    """h: how high the yard hangs over the town; hook: how far the hook still is above the ring; drop: the yard is this far below the ring (it fell); sw: swing in degrees; ship: extra height of the ship"""
    X["z_gnd"].location.z = -.06 - h; X["z_rim"].location.z = X["z_hole"].location.z = 1.3 if h > 1 else -9; piv = 62; s = rad(sw)
    X["z_isl"].scale = (1, 1, 1); X["z_soup"].location = (KX, 0, -600)
    for n, y, dz in (("z_isl", 0, -drop), ("z_hook", 8.0, hook)): X[n].rotation_euler = (0, s, 0); X[n].location = (KX - piv * SN(s), y, piv * (1 - C(s)) + dz)
    X["z_ship"].location = (KX, 8, 62 + hook + ship); X["z_ship"].rotation_euler = (0, 0, .35 * SN(X.get("abs", 0) * .5)); X["z_cl"].location.z = clouds; X["z_dust"].location.z = -200
def dirt(t, k=1.0, down=0.0):  # clods fly out of the ground and fall
    X["z_dust"].location = (KX, 2, -down)
    for o, a, r, v, z in X["z_dirt"]: q = max(0, t - z * .15); o.location = ((r + q * 5 * k) * C(a), (r + q * 5 * k) * SN(a), max(-1.5 - 0 * down, v * k * q * 1.3 - 9 * q * q)); o.scale = (max(.01, 1 - q * .25),) * 3
# ---------------------------------------------------------------- Zorb's throne room
def earth(r, loc, parent=None, seed=2):
    P = F.empty("earth", loc, parent); F.link(P); blob((0, 0, 0), r, M("#1f8cff", rough=.35, var=.06, emit=.8), 1, P, 0, 4); g = M("#4fd048", var=.1, emit=.8); rn = random.Random(seed)
    for a, e, s in ((-.55, .35, .50), (-.25, -.35, .40), (.45, .15, .52), (.75, -.45, .30), (-1.2, -.1, .42), (1.5, .4, .5), (.05, .85, .30), (2.4, -.2, .55), (3.4, .3, .5)): blob((r * .70 * SN(a) * C(e), -r * .70 * C(a) * C(e), r * .70 * SN(e)), r * s * .92, g, rn.randint(0, 60), P, .22, 3)
    w = M("#ffffff", var=.02, emit=.5); [blob((r * .98 * SN(a) * C(e), -r * .98 * C(a) * C(e), r * .98 * SN(e)), (r * .26, r * .08, r * .07), w, i, P, .1, 2) for i, (a, e) in enumerate(((-.35, .05), (.3, .55), (.55, -.2), (-.7, -.45), (0, -.7)))]; return P
def build_ship():
    F.CUR[0] = "zship"; random.seed(12); W, D, H = 9.5, 12.0, 15.0; pu = RS.solid("zwall", "#2f8fa8", .45, var=.08, size=4); pu2 = RS.solid("zwall2", "#2270a0", .40, var=.08, size=3); dk = RS.solid("zdark", "#16284e", .35, var=.08); fl = RS.solid("zfloor", "#1d4a78", .22, var=.10, size=3); gold = RS.solid("zgold", "#ffb81e", .25, metal=.4, var=.05); teal, pink, amb = RS.glow("zteal", "#ff9a3a", 1.5), RS.glow("zpink", "#ff5a7a", 1.1), RS.glow("zamb", "#ffb83a", 1.1); red = RS.solid("zvelvet", "#e8184a", .7, var=.10); wh = RS.solid("zwhite", "#fff2dc", .5, var=.04)
    box((KS, -7, -.1), (2 * W, 40, .2), fl, bevel=0); box((KS, D + .3, H / 2), (2 * W, .6, H), pu, bevel=0); [box((KS + s * (W + .3), -7, H / 2), (.6, 40, H), pu, bevel=0) for s in (-1, 1)]; box((KS, -7, H + .2), (2 * W, 40, .4), dk, bevel=0); box((KS, -27.2, H / 2), (2 * W, .4, H), pu, bevel=0)
    for y in (-18.8, -14.4, -10, -5.6, -1.2, 3.2, 7.6):
        for s in (-1, 1): box((KS + s * (W - .22), y, H / 2), (.45, .9, H), pu2, bevel=.12); box((KS + s * (W - .48), y, H / 2), (.08, .20, H - 1.5), teal, bevel=0); s and box((KS + s * (W - .12), y + 2.2, 4.4), (.22, 2.7, 3.2), dk, bevel=.2); box((KS + s * (W - .26), y + 2.2, 4.4), (.06, 1.9, 2.4), (pink, amb, teal)[int(y * 3) % 3], bevel=.02)
        box((KS, y, H - .15), (2 * W, .8, .5), pu2, bevel=.1); box((KS, y, H - .45), (2 * W - 3, .2, .08), teal, bevel=0)
    [box((KS + s * (W - .3), -7, .35), (.6, 40, .7), gold, bevel=.1) for s in (-1, 1)]; box((KS, D - .1, .35), (2 * W, .3, .7), gold, bevel=.1)
    box((KS, .5, .02), (4.4, 19, .05), red, bevel=0); [box((KS + s * 2.3, .5, .03), (.22, 19, .07), gold, bevel=0) for s in (-1, 1)]
    # the round window with the Earth in it
    sk = Image.new("RGB", (1024, 1024), (20, 22, 92)); d = ImageDraw.Draw(sk)
    for i in range(420): x, y, r = random.randint(0, 1023), random.randint(0, 1023), random.choice((1, 1, 2, 2, 3, 5)); d.ellipse((x - r, y - r, x + r, y + r), fill=random.choice(((255, 255, 255), (255, 230, 150), (150, 230, 255))))
    g_ = Image.new("RGB", (1024, 1024)); q = ImageDraw.Draw(g_); q.ellipse((-200, 300, 700, 1200), fill=(120, 20, 150)); q.ellipse((500, -300, 1300, 420), fill=(10, 90, 170)); sk = Image.fromarray(np.clip(np.asarray(sk, np.int32) + np.asarray(g_.filter(ImageFilter.GaussianBlur(120)), np.int32), 0, 255).astype(np.uint8)); picture("zstars", sk, 10.6, 10.6, None, (KS, D - .12, 8.2), 1.0); mask = lathe([(5.0, 0), (7.6, 0)], pu, 72, None, (KS, D - .16, 8.2)); mask.rotation_euler = (PI / 2, 0, 0); ring(5.0, .42, gold, (KS, D - .3, 8.2), (PI / 2, 0, 0), None, n=80); ring(5.6, .10, teal, (KS, D - .25, 8.2), (PI / 2, 0, 0), None, n=80); e_ = earth(2.5, (KS + 2.0, D - .1, 9.6)); e_.scale = (1, .12, 1); X["z_earth"] = e_; VW.wm(lambda t: setattr(e_.rotation_euler, "y", .05 * SN(t * .8)))
    # the throne: gold, red velvet, much too big, on two steps
    [cyl((KS, 7.4, z0), (KS, 7.4, z1), r, r, m, 60) for z0, z1, r, m in ((0, .45, 4.3, gold), (.45, .9, 3.6, pu2))]; TH = E("z_throne", (KS, 7.6, .9)); box((0, 0, 1.1), (3.7, 2.8, 2.0), gold, bevel=.2, parent=TH); box((0, -.15, 2.2), (3.0, 2.5, .5), red, bevel=.22, parent=TH); box((0, 1.25, 4.6), (3.9, .7, 6.0), gold, bevel=.25, parent=TH); box((0, .86, 4.7), (3.0, .2, 4.6), red, bevel=.1, parent=TH); [box((s * 1.75, -.1, 2.9), (.6, 2.6, 1.0), gold, bevel=.2, parent=TH) for s in (-1, 1)]; [blob((s * 1.75, -1.35, 3.45), .42, RS.solid("zgem", "#2affd8", .15), 1, TH, 0, 3) for s in (-1, 1)]; [blob((x, 1.25, z), .5, gold, 1, TH, 0, 3) for x, z in ((-1.7, 7.8), (0, 8.4), (1.7, 7.8))]; [blob((x, .73, z), .09, gold, 1, TH, 0, 2) for x in (-.8, 0, .8) for z in (3.4, 4.6, 5.8, 6.6)]
    # the console with THE button
    CN = E("z_con", (KS + 5.6, 1.2, 0)); cyl((0, 0, 0), (0, 0, 2.5), 1.5, 1.05, dk, 40, CN); cyl((0, 0, 2.5), (0, 0, 2.85), 1.55, 1.7, RS.solid("zyel", "#ffd21a", .35, var=.03), 48, CN); bk = RS.solid("zblk", "#1a1420", .5); [box((1.66 * C(a), 1.66 * SN(a), 2.68), (.10, .34, .36), bk, (0, 0, a), .02, CN) for a in [2 * PI * i / 12 for i in range(12)]]; cyl((0, 0, 2.85), (0, 0, 2.98), 1.15, 1.10, wh, 48, CN); B_ = E("z_btn", (0, 0, 2.98), CN); rb = bpy.data.materials.new("zbtn"); rb.use_nodes = True; b = rb.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = cast.lin("#ff1420"); b.inputs["Emission Color"].default_value = cast.lin("#ff1420"); b.inputs["Emission Strength"].default_value = .45; b.inputs["Roughness"].default_value = .18; lathe([(.95, -.2), (.95, .28), (.88, .44), (.70, .54), (.35, .60), (0, .61)], rb, 56, B_)
    SG = F.empty("zsgn", (0, 4.2, 4.9), CN); F.link(SG); box((0, 0, 0), (.16, .16, 9.8), dk, parent=SG); box((0, -.05, 2.9), (3.4, .2, 1.7), wh, bevel=.08, parent=SG); [setattr(text(s, (0, -.18, z), k, RS.glow("zred" + s, "#e01030", .8), ext=.03), "parent", SG) for s, z, k in (("DO NOT", 3.27, .74), ("PRESS", 2.52, .80))]
    # his shopping: everything he ever bought, with what he paid (Easter eggs)
    for z in (3.0, 6.0): box((KS - W + 1.2, 1.2, z), (1.9, 9.6, .24), gold, bevel=.06)
    def tag(y, z, a): box((KS - W + 2.24, y, z), (.06, 1.7, .62), wh, bevel=.03); text(a, (KS - W + 2.30, y, z), .36, RS.glow("ztag" + a, "#5a1090", .6), (90, 0, 90), .01)
    bx = KS - W + 1.2; blob((bx, -2.0, 4.1), .85, RS.solid("zmoon", "#e8e4d8", .8, var=.2, size=.8), 4, None, .05, 3); tag(-2.0, 2.9, "2 SOCKS"); blob((bx, 1.2, 4.1), .72, RS.solid("zsat", "#ffb25a", .5), 1, None, 0, 3); ring(1.1, .10, RS.solid("zsatr", "#ff7ab0", .4), (bx, 1.2, 4.1), (.4, .2, 0), None, (1, 1, .5)); tag(1.2, 2.9, "1 COOKIE"); blob((bx, 4.2, 4.05), .85, RS.solid("zmars", "#ff5a2a", .7, var=.2, size=.8), 2, None, .05, 3); tag(4.2, 2.9, "1 NAP")
    F.CUR[0] = "zship"; ct = F.cat(bx, 3.6, 6.12, 65); X["z_cat2"] = ct; tag(3.6, 5.9, "NOT 4 SALE"); cyl((bx, -.6, 6.1), (bx, -.6, 7.3), .55, .42, RS.solid("zcone", "#ff7a1e", .5), 24); tag(-.6, 5.9, "FREE")
    light("AREA", (KS, -2, H - 1), 1500, "#ffe8d0", 9, (KS, 2, 0)); light("AREA", (KS, 3, H - 1.2), 900, "#ffd8b0", 7, (KS, 11, 4)); light("AREA", (KS + 7, -9, 9), 500, "#7af0ff", 6, (KS - 3, 3, 4), shadow=False)
    F.CUR[0] = None
VW.SETS["zship"] = build_ship
VW.MOOD["zship"] = dict(hor="#1c4a70", top="#1c4a70", amb=.85, sun=("#ffffff", .0, (.2, .5, -.8)), fog=("#4aa0c0", 60, 300, .12), key=("#fff2e4", 2.2), rim=("#ffd9b0", 2.6)); VW.SETMOOD["zship"] = "zship"
# ---------------------------------------------------------------- the school hallway in stronger colours (own texture names, so another film's hallway keeps its look)
_hall = VW.SETS["shall"]
def build_hall():
    keep = RS.plaster, RS.steel, RS.tile_tex; RS.plaster = lambda n, *a, **k: keep[0]("z" + n, "#ffc878", "#f0a850"); RS.steel = lambda n, c, **k: keep[1]("z" + n, dict(st1="#1466e8", st2="#ffab14").get(n, c), **k); RS.tile_tex = lambda n, c, **k: keep[2]("z" + n, "#10a090", **k)
    try: _hall()
    finally: RS.plaster, RS.steel, RS.tile_tex = keep
VW.SETS["shall"] = build_hall
