"""The Listener (the scary story): a street of forty lamps at night, the kid's house (front room, hallway, kitchen), the bakery with the oven that never goes out, and the Listener himself.
Import before VW.film(). Sets: lstreet (street along x, the kid's house number 39 at x L0, the bakery on the corner at L0 - 58), lhome (inside the house: the front wall with door and window is y +5,
the hallway runs away from x +6 to the kitchen), lbake (inside the bakery). Props: lis / lisglass / liscow / lisrun / lissit (the Listener in five poses, feet at the origin, facing -y), thing, torch, cone."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
from PIL import Image
import film as F, cast, soft_hair, villain_world as VW
from film import M, box, cyl, blob, mesh, link, text
X, R = VW.X, VW.R; T_ = soft_hair.TINT; sign = VW.sign; rad = math.radians
L0, H0, K0 = 6000.0, 6400.0, 6800.0; MS = 1.42  # MS = the Listener's size (5.3 tall as built -> 7.5: taller than a door, about 1.6 kids)
NL = 20; LX = lambda i: L0 + 29.6 - 8 * (i % NL) - (4 if i >= NL else 0); LY = lambda i: 8.9 if i < NL else -8.9; GONE = 4  # 40 lamps: 0..19 on the house side (+y), 20..39 across the street; GONE = the one that is missing in the morning
# ---------------------------------------------------------------- the cast: half fluffy hair, half blocky hair (blocky=style)
C = dict(glow="#ffffff", glow2="#ffffff")
cast.CAST.update({
 "lead": dict(skin="#edbd98", hair=T_["copper"], style="swoop", cloth="#ffb81e", cloth2="#e69c10", legs="#2f4fb8", **C),
 "gpa": dict(skin="#e4b48e", hair=T_["silver"], style="short", blocky="flat", cloth="#4c7a5c", cloth2="#3f664c", legs="#6a5a48", plaid=1, **C),
 "mom": dict(skin="#c98d62", hair=T_["black"], style="waves", cloth="#12a08c", cloth2="#0d8674", legs="#3a3550", **C),
 "dadl": dict(skin="#b06a44", hair=T_["brown"], style="short", blocky="cut", cloth="#c8443a", cloth2="#a8362e", legs="#2e3a52", **C),
 "nb1": dict(skin="#f0c8a8", hair=T_["blue"], style="messy", blocky="spike", cloth="#7a45d8", cloth2="#6436bc", legs="#33334a", **C),
 "nb2": dict(skin="#8a5a3c", hair=T_["purple"], style="afro", cloth="#3fa35a", cloth2="#348a4c", legs="#4a5272", **C),
 "nb3": dict(skin="#d9a47c", hair=T_["red"], style="bob", blocky="bob", cloth="#3f7fd0", cloth2="#356cb4", legs="#2e3a52", **C),
 "nb4": dict(skin="#f1c9a8", hair=T_["blonde"], style="buns", cloth="#16a0a6", cloth2="#0f858a", legs="#5a4a3c", **C),
 "baker": dict(skin="#e2ab84", hair=T_["green"], style="short", blocky="cut", cloth="#f4f1ea", cloth2="#dcd8cc", legs="#6a5a48", **C)})
VW.SCALE.update(lead=.86, gpa=.98, mom=.98, dadl=1.02, nb1=.84, nb2=1.0, nb3=.96, nb4=.82, baker=1.03)
def _blocky(r, style):
    """classic block hair: one chunky low-poly shell with flat faces and a few big wedges, rigid on the head"""
    c = cast.CAST[r.who]["hair"]; m = cast.mat("bh_" + r.who, c[1], rough=.8, glow=.14); HC = cast.HC; NK = (0, 0, 4.02); n, rows = 12, 6; front, side, back = dict(cut=(.36, .0, -.3), flat=(.44, .14, -.12), bob=(.34, -.5, -.52), spike=(.38, .02, -.28))[style]
    P = lambda az, el, s=1.11: HC + V((0, .02, .03)) + V(cast.sup(rad(az), el, .5)) * s
    vs = [P(360 * i / n + 15, -.6 + (math.pi / 2 + .6) * j / rows) for j in range(rows + 1) for i in range(n)]; fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)]
    av = lambda f, a: sum(vs[q][a] for q in f) / 4; fs = [f for f in fs if not (av(f, 1) < HC.y - .16 and av(f, 2) < HC.z + front) and av(f, 2) > HC.z + (side if av(f, 1) < HC.y + .3 else back)]
    def put(vs_, fs_, sol=0):
        me = bpy.data.meshes.new("bhair"); me.from_pydata([tuple(v) for v in vs_], [], fs_); me.materials.append(m); o = bpy.data.objects.new("bhair", me); cast.sc.collection.objects.link(o)
        if sol: s_ = o.modifiers.new("s", "SOLIDIFY"); s_.thickness = sol; s_.offset = 1
        b = o.modifiers.new("b", "BEVEL"); b.width = .02; b.segments = 1; o.visible_shadow = False; cast.hang(o, r.neck, NK); r.objs.append(o); return o
    put(vs, fs, .07)
    def wedge(base, size, tip, k=.25):  # a block that narrows to its tip (tip = offset of the far face)
        b = V(base); t = V(tip); n_ = t.normalized(); u = V((1, 0, 0)) - n_ * n_.x; u = (u if u.length > .3 else V((0, 1, 0)) - n_ * n_.y).normalized(); v = n_.cross(u); x, y = size[0] / 2, size[1] / 2; q4 = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        a = [b + u * (sx * x) + v * (sy * y) for sx, sy in q4]; d = [b + t + u * (sx * x * k) + v * (sy * y * k) for sx, sy in q4]; put(a + d, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    if style in ("cut", "spike", "bob"):  # a fringe of big square teeth
        for k_, az in enumerate((-52, -26, 0, 26, 52)): p = P(az, .62, 1.13); wedge((p.x, p.y, p.z), (.27, .17, 0), (.03 * (k_ - 2), -.02, -(.3 if style == "bob" else .2 + .08 * (k_ % 2))), .45)
    if style == "spike": [wedge(P(az, el, 1.06), (.34, .34, 0), V(cast.sup(rad(az), el)).normalized() * .42 + V((0, .1, .1)), .12) for az, el in ((0, 1.1), (70, 1.0), (-70, 1.0), (180, 1.0), (120, .6), (-120, .6), (35, .55), (-35, .55), (0, 1.5))]
    if style == "flat": p = P(0, 1.57, 1.1); wedge((p.x, p.y + .04, p.z - .2), (.98, .96, 0), (0, 0, .2), .82)
    if style == "cut": p = P(60, .9, 1.08); wedge((p.x, p.y, p.z), (.3, .5, 0), (.16, 0, .22), .3)  # one cowlick
    r.objs.remove(r.hair); r.hair.hide_render = True; r.hair.hide_viewport = True
_dress0 = VW.dress
def dress(r):
    _dress0(r)
    if cast.CAST[r.who].get("blocky"): _blocky(r, cast.CAST[r.who]["blocky"])
VW.dress = dress
_save0 = Image.Image.save
def _save(self, fp, *a, **k):  # several Blender processes share the picture cache: a picture appears there only when it is finished
    if not (isinstance(fp, str) and fp.startswith(cast.TMP)) or getattr(_save0, "__name__", "") == "_save": return _save0(self, fp, *a, **k)
    q = f"{fp[:-4]}.{os.getpid()}{fp[-4:]}"; _save0(self, q, *a, **k); os.replace(q, fp)
Image.Image.save = _save
# ---------------------------------------------------------------- moods: the dark ones keep a blue rim and a face you can read on a phone
VW.MOOD["lnight"] = dict(hor="#3a4c96", top="#161f4c", amb=.62, sun=("#9db4ff", 1.0, (.3, .5, -.81)), fog=("#2c3c78", 60, 320, .2), key=("#ffe2b8", .8), rim=("#6f9bff", 1.1))
VW.MOOD["ldark"] = dict(hor="#1e2b60", top="#0a0f2a", amb=.33, sun=("#8fa8ff", .55, (.3, .5, -.81)), fog=("#182250", 40, 240, .28), key=("#a9bcff", .32), rim=("#5f8dff", 1.7))
VW.MOOD["lwarm"] = dict(hor="#3a4a8a", top="#1a2450", amb=.8, sun=("#ffe9c8", .9, (.25, .45, -.86)), fog=("#58462f", 90, 400, .06), key=("#fff0d8", 1.0), rim=("#ffc58a", .9))
VW.MOOD["lindark"] = dict(hor="#1c2858", top="#0a0f2a", amb=.36, sun=("#8fa8ff", .5, (.25, .45, -.86)), fog=("#10183a", 30, 170, .32), key=("#a9bcff", .34), rim=("#5f8dff", 1.6))
VW.MOOD["lbake"] = dict(hor="#3a2a4a", top="#1a1430", amb=.9, sun=("#ffd9a8", 1.1, (.2, .5, -.84)), fog=("#6a3a22", 90, 400, .08), key=("#ffe6c0", 1.0), rim=("#ff8a3a", 1.3))
VW.MOOD["lmorn"] = dict(hor="#ffd9b0", top="#7fb4ff", amb=.95, sun=("#fff0d8", 2.6, (.35, .5, -.79)), fog=("#ffd8b8", 80, 400, .2), key=("#fff4e6", .85), rim=("#ffd08a", .9))
VW.SETMOOD.update(lstreet="lnight", lhome="lwarm", lbake="lbake")
def _glow(loc, s, col="#ffe2a0", e=7.0, parent=None):
    o = VW._sphere(loc, s, M(col, emit=e, fogon=False, var=0), 12); link(o); o.visible_shadow = False
    if parent: o.parent = parent
    return o
def _nosh(*os_):
    for o in os_: o.visible_shadow = False
    return os_[0]
def wl(c, s, m): return _nosh(box(c, s, m, bevel=0))
# ---------------------------------------------------------------- the street
def build_lstreet():
    F.CUR[0] = "lstreet"; g = random.Random(11); xc = L0 - 50; VW.quad(L0 - 260, -200, L0 + 160, 260, M("#4f9a48", var=.1, scale=.45, rough=.95), -.04)
    box((xc, 0, .0), (300, 9.6, .1), VW.ASPH(), bevel=0); [box((x, 0, .06), (2.2, .16, .02), M("#e8e2c8"), bevel=0) for x in range(int(L0) - 190, int(L0) + 90, 5)]
    for sy in (-1, 1): box((xc, sy * 6.9, .08), (300, 4.2, .2), VW.WALK(), bevel=0); box((xc, sy * 4.86, .12), (300, .22, .28), M("#aeb2bc"), bevel=0)
    box((L0 - 70, 60, .0), (9.6, 110, .1), VW.ASPH(), bevel=0); box((L0 - 70, -60, .0), (9.6, 110, .1), VW.ASPH(), bevel=0)  # the cross street at the corner
    # the lamps: each on its own empty (one of them is gone in the morning); the glow ball is what clicks off
    X["lamps"] = []; dk = M("#2a2f44", var=.05, rough=.5)
    for i in range(2 * NL):
        x, y = LX(i), LY(i); sy = 1 if y > 0 else -1; P = F.empty("lamp", (x, y, 0)); link(P); cyl((0, 0, 0), (0, 0, 8.4), .17, .11, dk, 8, P); box((0, 0, .4), (.5, .5, .8), dk, parent=P); cyl((0, 0, 8.3), (0, -sy * 1.35, 8.75), .08, .07, dk, 6, P)
        box((0, -sy * 1.35, 8.72), (1.0, 1.0, .26), dk, bevel=.08, parent=P); box((0, -sy * 1.35, 8.48), (.62, .62, .26), M("#30354c", rough=.4), parent=P); gl = _glow((0, -sy * 1.35, 8.42), (.36, .36, .2), parent=P)
        box((x, y, .2), (.8, .8, .06), M("#3a3f52", var=.04), bevel=0); X["lamps"].append(dict(x=x, y=y - sy * 1.35, P=P, g=gl))
    X["pool"] = [F.light("SPOT", (L0, 0, -30), 0, "#ffd9a0", .35, spot=118) for _ in range(6)]
    for l in X["pool"]: l.data.spot_blend = .55; l.rotation_euler = (0, 0, 0)
    # houses: the kid's own (39) has a porch and a real window you can see into
    cols = [("#e8c58a", "#8a4a3c"), ("#9fc7e8", "#3a4f78"), ("#e8a0a0", "#6a3a4a"), ("#b9e0b0", "#3f6a4c"), ("#e0d0f0", "#5a4a86"), ("#f0d9b8", "#7a5a3c")]
    for k in (1, -1, -2, -3, -6, -7, -8, -9): c = cols[k % 6]; F.house(L0 + 14 * k, 16.4, 0, c[0], c[1], seed=k + 20, door_c=("#7a2f2a", "#2f5a7a", "#3f6a4c")[k % 3], number=str(39 + 2 * k)); [box((L0 + 14 * k, yy, .1), (2.2, 1.0, .06), VW.WALK(), bevel=0) for yy in (9.3, 10.4)]
    for k in range(1, -9, -1): c = cols[(k + 3) % 6]; F.house(L0 + 7 + 14 * k, -16.4, 180, c[0], c[1], seed=k + 40, door_c="#5a4a86")
    hx = L0; F.house(hx, 16.4, 0, "#f0d9b8", "#b0443a", seed=3, opens=[(2.0, 2.2, 4.8, 7.0, 0)], number="39"); box((hx, 16.4, .12), (10.4, 8.4, .2), M("#b97a48", var=.1), bevel=0)
    box((hx, 10.3, .3), (10.6, 3.2, .6), M("#c9a877", var=.08), bevel=.04); box((hx, 8.5, .15), (3.0, .9, .3), M("#bfa070", var=.06)); [box((hx + sx * 5.0, 8.9, 4.5), (.32, .32, 8.4), VW.TRIM()) for sx in (-1, 1)]; _nosh(box((hx, 10.2, 8.8), (11.2, 3.6, .25), M("#b0443a", var=.06)))
    [box((hx + sx * 3.35, 8.9, 1.35), (3.0, .12, .12), VW.TRIM()) for sx in (-1, 1)]; [box((hx + sx * (1.9 + .5 * q), 8.9, .98), (.1, .1, .8), VW.TRIM(), bevel=0) for sx in (-1, 1) for q in range(7)]
    X["porchg"] = _glow((hx - 2.3, 11.6, 6.3), (.24, .24, .3), e=6); X["porchl"] = F.light("POINT", (hx - 2.2, 10.4, 6.0), 900, "#ffd9a0", .3); X["inl"] = F.light("POINT", (hx + 2.6, 15.5, 6.5), 1600, "#ffe6c0", .5, shadow=False)
    [box((hx, yy, .1), (2.4, 1.0, .06), VW.WALK(), bevel=0) for yy in (8.9,)]
    for k in range(1, -10, -1):  # fences, bushes, trees between the yards
        x = L0 + 14 * k + 7
        if k not in (-4, -5): VW.fence(x - (1.2 if k == 0 else 4.6), x + (1.2 if k == -1 else 4.6), 9.2); VW.bush(x + g.uniform(-2, 2), 10.6, g.uniform(.8, 1.2), k + 30, "#2f7a44")
        if k % 2: VW.tree(x, 13.5 + g.uniform(0, 3), g.uniform(1.0, 1.3), seed=k + 9)
    for k in range(0, -9, -1): VW.fence(L0 + 14 * k - 4, L0 + 14 * k + 4.4, -9.2, "#d8d2c4"); (k % 2 == 0) and VW.tree(L0 + 14 * k, -12.5, 1.15, seed=k + 70)
    VW.mailbox(L0 - 31, 8.3); X["cornersign"] = sign("MAPLE ST", (L0 - 64.6, 5.6, 7.2), .5, 0, bc="#2f7a44", ink="#f4f1ea"); box((L0 - 64.6, 5.66, 3.6), (.14, .14, 7.2), dk)
    # the bakery on the corner: the one warm window in town that never goes dark
    bx = L0 - 56.5; wc = M("#e8a25a", var=.06, kind="siding"); box((bx, 17.5, 5), (13, 10, 10), wc, bevel=0); box((bx, 12.3, 10.3), (13.6, .5, .8), M("#8a4a3c")); box((bx - 2.4, 12.42, 3.6), (6.2, .1, 4.4), M("#ffd08a", emit=2.4, fogon=False, var=0), bevel=0)
    [box((bx - 2.4 + sx * 3.2, 12.36, 3.6), (.24, .2, 4.7), VW.TRIM()) for sx in (-1, 1)]; [box((bx - 2.4, 12.36, z), (6.6, .2, .24), VW.TRIM()) for z in (1.3, 5.9)]; [blob((bx - 4.4 + 1.0 * q, 12.3, 1.75), (.42, .12, .26), M("#7a4a22", var=.1), q, None, .1, 1) for q in range(5)]
    box((bx + 4.0, 12.42, 3.2), (2.8, .1, 6.4), M("#ffc070", emit=2.0, fogon=False, var=0), bevel=0); [box((bx + 4.0 + sx * 1.5, 12.36, 3.2), (.24, .2, 6.6), VW.TRIM()) for sx in (-1, 1)]; box((bx + 4.0, 12.36, 6.5), (3.2, .2, .24), VW.TRIM())
    for q in range(9): box((bx - 6 + 1.5 * q, 11.6, 7.2), (1.5, 1.7, .14), M("#d8483a" if q % 2 else "#f4efe4", var=.04), rot=(rad(18), 0, 0), bevel=0)
    sign("BAKERY", (bx, 12.0, 8.9), 1.0, 0, (7.4, 1.7), "#5a2a1a", "#ffd88a", emit=2.2); X["bakel"] = F.light("POINT", (bx + 2, 9.0, 4.2), 2600, "#ffb866", .8)
    for k, x in enumerate((L0 - 78, L0 - 92, L0 - 106)): VW.tree(x, 11 + 2 * (k % 2), 1.2, seed=k + 90)
    # the sky: stars (one bunch of them makes a big grin), the moon, dark hills
    S_ = F.empty("stars", (0, 0, 0)); link(S_); X["stars"] = S_; sm = M("#f4f6ff", emit=5, fogon=False, var=0)
    for q in range(70): a = g.uniform(.15, 2.99); b = g.uniform(.12, 1.0); d = 420; _nosh(box((xc - 40 + d * math.cos(a) * math.cos(b), d * math.sin(a) * math.cos(b), d * math.sin(b)), (g.uniform(1.0, 2.0),) * 3, sm, bevel=0, parent=S_))
    for q in range(11): u = -1 + q / 5; _nosh(box((L0 - 330, 60 + 26 * u, 150 + 22 * u * u), (2.3,) * 3, sm, bevel=0, parent=S_))  # the grin in the stars, over the far end of the street
    [_nosh(box((L0 - 330, 60 + sx * 11, 186), (2.6,) * 3, sm, bevel=0, parent=S_)) for sx in (-1, 1)]; mo = VW._sphere((L0 + 60, 380, 190), 17, M("#f6f2dc", emit=3.2, fogon=False, var=0), 20); link(mo); mo.parent = S_
    [blob((xc + x, y, -q * .55), (q, q * .9, q * .5), M("#3f8a4c", var=.12, scale=.2), i, None, .25, 2) for i, (x, y, q) in enumerate([(-150, 120, 44), (-60, 140, 58), (40, 126, 46), (130, 110, 40), (-230, 40, 50), (-240, -60, 44)])]
def lamps(f=None, fx=None, k=1.0, gone=False):
    """which lamps burn: f(i, x) -> bool (None = all). The six real lights go to the burning lamps nearest to x = fx"""
    on = []
    for i, l in enumerate(X["lamps"]):
        b = (f is None or f(i, l["x"])) and not (gone and i == GONE); l["g"].scale = (.36, .36, .2) if b else (.001,) * 3; l["P"].location.z = -40 if (gone and i == GONE) else 0
        if b: on.append(l)
    on.sort(key=lambda l: abs(l["x"] - (L0 - 24 if fx is None else fx)))
    for q, o in enumerate(X["pool"]):
        if q < len(on): o.location = (on[q]["x"], on[q]["y"], 8.3); o.data.energy = 3000 * k
        else: o.data.energy = 0
# ---------------------------------------------------------------- inside the house
def build_lhome():
    F.CUR[0] = "lhome"; W = M("#f0d9b8", var=.05, scale=.3); WD = M("#b9824e", kind="siding", var=.1); T = VW.TRIM(); dk = M("#2a2f44", var=.05); x = H0
    box((x, -4.5, -.1), (26.4, 19.4, .2), M("#c08a56", var=.1, scale=.6, kind="siding"), bevel=0); box((x - 2, -5, .03), (9, 6, .05), M("#c8443a", var=.08), bevel=.02); box((x - 2, -5, .05), (7.6, 4.6, .05), M("#f0c860", var=.06), bevel=.02)
    P = F.empty("front", (x, 5, 0)); link(P); F.wall(26, 12, [(-11, 2.2, -6.6, 7.2), (4.3, 0, 7.7, 8.4)], W, P); _nosh(*P.children); F.frame(-11, 2.2, -6.6, 7.2, T, P, -.2, bars=False); F.frame(4.3, 0, 7.7, 8.4, T, P, -.2, bars=False, sill=False)
    wl((x - 13, -4.5, 6), (.35, 19.4, 12), W); wl((x + 13, -4.5, 6), (.35, 19.4, 12), W); wl((x, -14, 6), (26.4, .35, 12), W); wl((x, 10, 12.1), (40, 70, .2), M("#e8dcc8", var=.04))
    [box(c, s, WD, bevel=0) for c, s in (((x - 12.8, -4.5, 1.3), (.1, 19, 2.6)), ((x + 12.8, -4.5, 1.3), (.1, 19, 2.6)), ((x, -13.8, 1.3), (26, .1, 2.6)), ((x - 9.2, 4.78, .45), (7.4, .1, .9)), ((x + 10.4, 4.78, 1.3), (5.0, .1, 2.6)), ((x - 1.2, 4.78, 1.3), (10.8, .1, 2.6)))]
    # the front door (it locks), the curtains, the porch outside the window with the dark street behind
    dc = M("#7a2f2a", rough=.5, var=.08); box((x - 3.2, 4.72, 3.2), (3.0, .2, 6.4), dc); [box((x - 3.2 + sx * .68, 4.6, z), (1.0, .08, 2.2), M("#8c3a32", rough=.5), bevel=.03) for sx in (-1, 1) for z in (1.7, 4.5)]; [box((x - 3.2 + sx * 1.62, 4.7, 3.3), (.26, .26, 6.6), T) for sx in (-1, 1)]; box((x - 3.2, 4.7, 6.6), (3.5, .26, .26), T)
    box((x - 2.1, 4.52, 3.0), (.2, .22, .2), M("#e0b04a", rough=.3, metal=.7)); X["bolt"] = box((x - 2.1, 4.5, 3.75), (.5, .12, .16), M("#e0b04a", rough=.3, metal=.7), bevel=.03)
    for sx in (-1, 1): box((x - 8.8 + sx * 2.5, 4.55, 4.7), (.9, .14, 5.6), M("#16a0a6", var=.1)); box((x - 8.8, 4.5, 7.6), (6.0, .16, .22), M("#8a5a34"))
    box((x - 8.8, 7.2, .0), (11, 4.2, .1), M("#c9a877", var=.08), bevel=0); [box((x - 8.8 + .55 * q, 9.2, 1.0), (.1, .1, 1.5), T, bevel=0) for q in range(-9, 10)]; box((x - 8.8, 9.2, 1.75), (10.6, .14, .14), T); VW.quad(x - 60, 9.4, x + 30, 120, M("#3a6a44", var=.1), -.1); box((x - 10, 30, .0), (160, 9, .06), VW.ASPH(), bevel=0)
    [box((x - 8.8 + dx, 52, h / 2), (10, 8, h), M(c, var=.06), bevel=0) for dx, h, c in ((-16, 9, "#9fc7e8"), (-3, 10, "#e8a0a0"), (10, 8.5, "#b9e0b0"))]; X["farg"] = [_glow((x - 8.8 + dx, 25.5, 8.4), .3) for dx in (-9, -1, 7)]
    # the stairs along the front wall, a dark landing above
    for k in range(8): box((x + 8.87 + .55 * k, 3.4, .275 * (k + 1)), (.55, 3.0, .55 * (k + 1)), WD if k % 2 else M("#a8743f", kind="siding", var=.1), bevel=.02)
    [box((x + 8.7 + 1.1 * k, 1.95, 1.5 + .55 * 2 * k + .5), (.14, .14, 2.2), T) for k in range(4)]; cyl((x + 8.6, 1.95, 2.9), (x + 12.9, 1.95, 7.2), .09, .09, WD, 8); box((x + 12.78, 3.4, 7.6), (.1, 2.8, 6.4), M("#1a1c2a", var=.03), bevel=0)
    # the hallway to the kitchen: a red runner, closed doors, pictures (one is the cat)
    for sx in (4.3, 7.7): wl((x + sx, 17.5, 6), (.3, 25, 12), W); box((x + sx + (.17 if sx < 6 else -.17), 17.5, 1.3), (.06, 25, 2.6), WD, bevel=0)
    box((x + 6, 17.5, -.1), (3.4, 25.4, .2), M("#b97a48", var=.1, kind="siding"), bevel=0); box((x + 6, 17, .03), (1.9, 22, .05), M("#a8362e", var=.08), bevel=.02)
    for q, (yy, sx) in enumerate(((10, -1), (14.5, 1), (19, -1), (23.5, 1))):
        wx = x + (4.48 if sx < 0 else 7.52); box((wx, yy, 3.2), (.1, 2.6, 6.4), M("#8c5a34", rough=.5, var=.1), bevel=.03); box((wx - sx * .08, yy + .9, 3.0), (.14, .16, .16), M("#e0b04a", rough=.3, metal=.7)); wx2 = x + (7.52 if sx < 0 else 4.48)
        box((wx2, yy, 5.0), (.08, 1.5, 1.8), M("#e0b04a", var=.05), bevel=.03); box((wx2 + sx * .05, yy, 5.0), (.04, 1.2, 1.5), M(("#9fc7e8", "#f0d9b8", "#b9e0b0", "#e0d0f0")[q], var=.1), bevel=0)
    F.cat(x + 7.4, 10 - .1, 4.6, -90).scale = (.45,) * 3  # (Easter egg: the framed picture nearest the front room is the gray cat)
    # the kitchen at the far end: the fridge stands right in line with the hallway
    kx, ky = x + 6, 37; box((kx, ky, -.1), (18.4, 14.4, .2), M("#e8e2d0", var=.04), bevel=0); [box((kx - 8.4 + 1.2 * i + .6, ky - 6.6 + 1.2 * j + .6, .01), (1.2, 1.2, .03), M("#7fb4c8", var=.05), bevel=0) for i in range(15) for j in range(12) if (i + j) % 2]
    KW = M("#bfe3ea", var=.04, scale=.3); wl((kx, 44, 6), (18.4, .35, 12), KW); wl((kx - 9, ky, 6), (.35, 14.4, 12), KW); wl((kx + 9, ky, 6), (.35, 14.4, 12), KW); wl((kx - 5.35, 30, 6), (7.3, .3, 12), KW); wl((kx + 5.35, 30, 6), (7.3, .3, 12), KW); wl((kx, 30, 10.2), (3.7, .3, 3.6), KW)
    ct = M("#f4efe4", var=.04); tp = M("#8a5a34", var=.08)
    for cx, w in ((kx - 5.6, 6.4), (kx + 5.6, 6.4)): box((cx, 43.0, 1.5), (w, 1.7, 3.0), ct); box((cx, 42.95, 3.1), (w + .2, 1.9, .2), tp); [box((cx - w / 2 + .9 + 1.55 * q, 42.1, 1.6), (1.3, .06, 2.2), M("#dcd6c8", var=.04), bevel=.03) for q in range(4)]
    [box((kx - 5.6 + 1.6 * q, 43.5, 7.6), (1.5, .9, 2.0), ct) for q in range(-2, 2)]; box((kx + 5.6, 43.8, 6.2), (3.4, .12, 2.6), M("#26304f", rough=.2), bevel=0)
    box((kx + 4.2, 42.9, 3.5), (1.1, 1.1, .5), M("#c8ccd4", metal=.6, rough=.3)); blob((kx + 7, 42.9, 3.6), (.5, .5, .42), M("#d8483a", var=.1), 3, None, .08, 2)
    fr = M("#f6f8fa", rough=.35, var=.03); box((kx, 43.2, 3.4), (2.9, 1.3, 6.8), fr, bevel=.06); box((kx, 42.52, 3.3), (2.6, .06, 6.3), M("#dfeefc", emit=.6, var=.02), bevel=0); [box((kx, 42.42, z), (2.5, .3, .08), M("#c8d4e0"), bevel=0) for z in (2.0, 3.6, 5.0)]
    [box((kx + sx * 1.39, 42.45, 3.4), (.12, .4, 6.8), fr, bevel=0) for sx in (-1, 1)]; box((kx, 42.45, 6.74), (2.9, .4, .12), fr, bevel=0); box((kx, 42.45, .06), (2.9, .4, .12), fr, bevel=0)
    [blob((kx + dx, 42.42, z + .3), (r_, r_ * .5, r_), M(c, var=.1), q, None, .1, 1) for q, (dx, z, r_, c) in enumerate(((-.7, 2.0, .28, "#d8483a"), (.1, 2.0, .3, "#f0c860"), (.7, 3.6, .26, "#3fa35a"), (-.5, 3.6, .3, "#f4efe4"), (.3, 5.0, .25, "#e8884a")))]
    D = F.empty("fridgedoor", (kx + 1.4, 42.3, 0)); link(D); X["fridge_door"] = D; box((-1.4, -.12, 3.4), (2.8, .24, 6.6), fr, bevel=.08, parent=D); box((-2.5, -.3, 3.6), (.12, .14, 1.8), M("#aab4c0", metal=.6, rough=.3), parent=D)
    cal = F.empty("cal", (kx - 2.6, 43.78, 5.0)); link(cal); box((0, 0, 0), (1.3, .04, 1.5), M("#fffaf0", var=.02), parent=cal, bevel=0); box((0, -.01, .52), (1.3, .05, .46), M("#d8483a"), parent=cal, bevel=0); tt = text("MARCH", (0, -.05, .52), .26, M("#fffaf0", var=0), ext=.01); tt.parent = cal
    [box((-.45 + .3 * (q % 4), -.03, .1 - .3 * (q // 4)), (.2, .02, .2), M("#e8e2d0"), parent=cal, bevel=0) for q in range(12)]  # (Easter egg: the calendar by the fridge still says MARCH)
    X["fridgel"] = F.light("POINT", (kx, 41.4, 3.6), 0, "#cfe8ff", .4, shadow=False)
    box((kx - 4.6, 35.5, 2.5), (4.2, 2.6, .2), tp); [box((kx - 4.6 + sx * 1.8, 35.5 + sy * 1.0, 1.2), (.2, .2, 2.4), tp) for sx in (-1, 1) for sy in (-1, 1)]; blob((kx - 4.6, 35.5, 2.9), (.45, .45, .3), M("#f0c860", var=.1), 5, None, .1, 2)
    # the far side of the front room: sofa, the bed with far too many lamps
    sf = M("#3f7fd0", var=.08); box((x - 6.5, -12.4, 1.1), (6.4, 2.2, 1.2), sf, bevel=.2); box((x - 6.5, -13.3, 2.4), (6.4, .7, 2.2), sf, bevel=.2); [box((x - 6.5 + sx * 3.3, -12.4, 1.6), (.7, 2.2, 2.0), sf, bevel=.2) for sx in (-1, 1)]; [box((x - 6.5 + sx * 1.5, -12.5, 1.95), (1.5, 1.2, .5), M("#f0c860", var=.08), rot=(rad(-60), 0, 0), bevel=.14) for sx in (-1, 1)]
    bd = M("#8a5a34", var=.08); box((x + 7.6, -11.4, .7), (8.0, 4.4, 1.0), bd); box((x + 7.6, -11.4, 1.45), (7.8, 4.2, .6), M("#f4efe4", var=.04), bevel=.12); box((x + 11.75, -11.4, 2.3), (.4, 4.6, 3.6), bd); box((x + 10.4, -11.4, 1.95), (1.7, 2.6, .5), M("#f4f6fa", var=.03), bevel=.2)
    X["lblanket"] = box((x + 6.4, -11.4, 2.05), (5.6, 4.3, .75), M("#3fa35a", var=.1), bevel=.25); box((x + 9.0, -11.4, 2.1), (.5, 4.3, .8), M("#f4efe4", var=.04), bevel=.2).parent = None
    X["hglow"] = []; shade = M("#f0c860", var=.06)
    def lamp(lx, ly, h=5.2, c="#ffe2a0"):
        cyl((lx, ly, 0), (lx, ly, h), .07, .06, dk, 8); cyl((lx, ly, 0), (lx, ly, .12), .5, .5, dk, 12); o = _glow((lx, ly, h + .45), (.6, .6, .55), c, 5.0); X["hglow"].append((o, tuple(o.scale))); cyl((lx, ly, h + 1.05), (lx, ly, h + 1.2), .5, .4, shade, 12)
    for lx, ly, h, c in ((x + 2.6, -12.8, 5.4, "#ffe2a0"), (x + 4.2, -9.2, 3.6, "#ffd0a0"), (x + 12.2, -8.6, 4.6, "#fff0c0"), (x + 9.8, -13.3, 6.2, "#ffe2a0"), (x + 6.4, -13.3, 4.4, "#ffc890"), (x - 11.6, -12.6, 5.6, "#ffe2a0"), (x - 12, 2.4, 5.6, "#ffe2a0")): lamp(lx, ly, h, c)
    for q in range(13): o = _glow((x + 3.2 + .7 * q, -13.75, 8.2 - .5 * math.sin(q / 12 * math.pi)), .16, ("#ff8a70", "#ffe08a", "#8ad8ff", "#a0f0a0")[q % 4], 5.0); X["hglow"].append((o, tuple(o.scale)))
    for cx, cy in ((x - 5, -4), (x + 6, -5), (x + 6, 17), (x + 6, 37)): o = _glow((cx, cy, 11.6), (.9, .9, .3), "#fff0d0", 5.0); X["hglow"].append((o, tuple(o.scale))); box((cx, cy, 11.85), (2.2, 2.2, .2), dk)
    X["hl"] = [(F.light("POINT", p, e, "#ffe6c0", 1.0, shadow=sh), e) for p, e, sh in (((x - 5, -4, 10.4), 1900, True), ((x + 6, -6, 10.4), 1900, False), ((x + 6, 17, 9.5), 1000, False), ((x + 6, 37, 10.4), 1700, False), ((x + 7, -11, 6), 500, False))]
    box((x - 12.7, -4, 6.4), (.1, 3.4, 2.4), M("#e0b04a", var=.05), bevel=.03); box((x - 12.62, -4, 6.4), (.06, 3.0, 2.0), M("#9fc7e8", var=.12), bevel=0); box((x + 1.2, 4.74, 6.8), (2.0, .1, 2.6), M("#2a2f44"), bevel=.03); box((x + 1.2, 4.68, 6.8), (1.7, .06, 2.3), M("#f4efe4", var=.03), bevel=0)
    X["clockh"] = box((x + 1.2, 4.62, 7.2), (.08, .04, .9), dk, bevel=0)
def home(on=True, k=1.0, fridge=0.0):
    """the lights of the house, all at once; fridge = how far its door stands open (0..1)"""
    for o, s in X["hglow"]: o.scale = s if on else (.001,) * 3
    for l, e in X["hl"]: l.data.energy = e * k if on else 0
    for o in X["farg"]: o.scale = (.3,) * 3 if on else (.001,) * 3
    X["fridge_door"].rotation_euler = (0, 0, rad(112 * fridge)); X["fridgel"].data.energy = 1200 * fridge
# ---------------------------------------------------------------- the bakery, inside
def build_lbake():
    F.CUR[0] = "lbake"; x = K0; W = M("#f0c890", var=.05, scale=.3); br = M("#a8553a", kind="brick"); WD = M("#8a5a34", var=.1, kind="siding"); T = VW.TRIM(); dk = M("#2a2f44", var=.05)
    box((x, 0, -.1), (26.4, 18.4, .2), M("#c89a68", var=.1, scale=.6, kind="siding"), bevel=0); wl((x, 9, 6), (26.4, .35, 12), W); wl((x - 13, 0, 6), (.35, 18.4, 12), W); wl((x + 13, 0, 6), (.35, 18.4, 12), W); wl((x, -9, 6), (26.4, .35, 12), W); wl((x, 0, 12.1), (27, 19, .2), M("#e8d4b0", var=.04))
    # the big oven: brick, an arch, and a fire that never goes out
    box((x + 3, 8.0, 4.2), (8.4, 1.8, 8.4), br, bevel=.06); box((x + 3, 8.2, 10.2), (3.0, 1.4, 3.8), br, bevel=.06); box((x + 3, 7.05, 2.9), (4.6, .2, 3.4), M("#1a1210", var=.02), bevel=0); cyl((x + 3, 7.15, 4.6), (x + 3, 6.95, 4.6), 2.3, 2.3, M("#1a1210", var=.02), 24)
    X["fire"] = [blob((x + 3 + dx, 7.0, 2.0 + dz), (r_, .2, r_ * 1.5), M(c, emit=e, fogon=False, var=0), q, None, .2, 2) for q, (dx, dz, r_, c, e) in enumerate(((0, .4, 1.1, "#ff7a1e", 5), (-.9, .1, .7, "#ffb03a", 6), (.9, .2, .75, "#ffb03a", 6), (0, .1, .6, "#ffe890", 8)))]; [_nosh(o) for o in X["fire"]]
    box((x + 3, 6.9, 1.0), (5.4, .5, .5), br, bevel=.05); [box((x + 3 + sx * 2.6, 6.95, 3.0), (.5, .4, 4.4), M("#8a4630", kind="brick")) for sx in (-1, 1)]; X["ovenl"] = F.light("POINT", (x + 3, 5.2, 2.8), 9000, "#ff9a3a", 1.2); X["bkl"] = F.light("POINT", (x - 3, -3, 10.2), 3600, "#ffd9a0", 1.2, shadow=False)
    # bread on the shelves, the counter, the door, a night window
    for z in (2.6, 4.6, 6.6): box((x - 6.4, 8.4, z), (8.2, 1.1, .16), WD); [blob((x - 9.9 + 1.0 * q, 8.3, z + .42), (.42, .3, .3) if (q + int(z)) % 3 else (.3, .3, .34), M(("#d99a4a", "#c8843a", "#e8b060")[q % 3], var=.12), q + int(z * 7), None, .1, 2) for q in range(8)]
    [box((x - 6.4 + sx * 4.1, 8.4, 3.6), (.16, 1.1, 7.2), WD) for sx in (-1, 1)]; box((x + 10.2, 4.5, 1.6), (3.6, 7.0, 3.2), M("#f4efe4", var=.04)); box((x + 10.2, 4.5, 3.3), (3.9, 7.3, .2), WD); [blob((x + 10.2, 2.4 + 1.3 * q, 3.75), (.5, .4, .34), M("#d99a4a", var=.12), q + 60, None, .1, 2) for q in range(4)]
    box((x - 12.76, -3.0, 3.2), (.2, 3.0, 6.4), M("#7a2f2a", rough=.5, var=.08)); [box((x - 12.74, -3.0 + sy * 1.62, 3.3), (.26, .26, 6.6), T) for sy in (-1, 1)]; box((x - 12.74, -3.0, 6.6), (.26, 3.5, .26), T); box((x - 12.6, -2.0, 3.0), (.2, .2, .2), M("#e0b04a", rough=.3, metal=.7))
    box((x + 12.78, -3, 5.6), (.1, 4.2, 3.4), M("#1c2858", var=.04, emit=.25), bevel=0); [box((x + 12.74, -3 + sy * 2.2, 5.6), (.2, .22, 3.8), T) for sy in (-1, 1)]; [box((x + 12.74, -3, z), (.2, 4.6, .22), T) for z in (3.8, 7.4)]
    sign("FRESH BREAD", (x - 6.4, 8.7, 9.2), .62, 0, bc="#5a2a1a", ink="#ffd88a")
    for q in range(17): _glow((x - 12 + 1.5 * q, 8.6, 10.9 - .6 * math.sin(q / 16 * math.pi)), .15, ("#ffe08a", "#ffb070")[q % 2], 5.0)
    # sleeping bags all over the floor (the people get put into them by the shots)
    X["bags"] = [(x - 8.0, -1.0, "#3f7fd0"), (x - 4.4, -1.6, "#c8443a"), (x - .8, -1.0, "#3fa35a"), (x + 2.8, -1.6, "#7a45d8"), (x + 6.4, -1.0, "#16a0a6"), (x - 6.2, -5.6, "#e8884a"), (x - 2.6, -5.2, "#f0c860"), (x + 1.0, -5.6, "#3f7fd0"), (x + 4.6, -5.2, "#c8443a")]
    for bx, by, c in X["bags"]: box((bx, by + .5, .42), (2.3, 4.2, .8), M(c, var=.1), bevel=.3); box((bx, by + 3.1, .3), (2.1, 1.3, .5), M("#f4f6fa", var=.03), bevel=.2)
    box((x + 7.4, 3.6, .3), (1.3, 1.7, .5), M("#f0c860", var=.1), bevel=.2); F.cat(x + 7.4, 3.5, .5, 200).scale = (.8,) * 3  # (Easter egg: the gray cat has a tiny sleeping bag by the oven)
VW.SETS.update(lstreet=build_lstreet, lhome=build_lhome, lbake=build_lbake)
# ---------------------------------------------------------------- the Listener: one seamless gray body (metaballs), bowl ears, a grin of long teeth that goes too far round, two small bright eyes
_MAT = {}
def _lm(n, c, r=.5, em=0, bump=0, c2=None):
    if n in _MAT: return _MAT[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r
    if em: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em
    if bump:
        tc = t.nodes.new("ShaderNodeTexCoord"); n1 = t.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 4.5; n1.inputs["Detail"].default_value = 9; mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 1.6); t.links.new(tc.outputs["Object"], mp.inputs[0]); t.links.new(mp.outputs[0], n1.inputs["Vector"])
        bp_ = t.nodes.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value = bump; bp_.inputs["Distance"].default_value = .05; t.links.new(n1.outputs[0], bp_.inputs["Height"]); t.links.new(bp_.outputs[0], b.inputs["Normal"])
        cr = t.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[1].position = .68; cr.color_ramp.elements[0].color = (*c2, 1); cr.color_ramp.elements[1].color = (*c, 1); t.links.new(n1.outputs[0], cr.inputs[0]); t.links.new(cr.outputs[0], b.inputs["Base Color"])
    _MAT[n] = m; return m
POSES = dict(  # per side s: arm = (elbow, wrist, finger direction), leg = (knee, ankle, toe); up = the whole upper body moves by this
    stand=dict(arm=lambda s: ((s * .86, 0, 2.2), (s * .72, -.35, 1.25), (0, -.03, -1)), leg=lambda s: ((s * .26, -.02, 1.0), (s * .24, .08, .08), (s * .26, -.3, .05))),
    glass=dict(arm=lambda s: ((s * 1.0, -.12, 2.75), (s * .98, -.5, 3.5), (0, -.02, 1)), leg=lambda s: ((s * .26, -.02, 1.0), (s * .24, .08, .08), (s * .26, -.3, .05))),
    cow=dict(arm=lambda s: ((s * .74, -.05, 2.42), (s * .2, -.5, 2.95), (-s * .22, -.1, .97)), leg=lambda s: ((s * .2, -.12, 1.0), (s * .2, .08, .08), (s * .16, -.3, .05))),
    run=dict(arm=lambda s: ((1.0, -.05, 2.5), (1.46, -.15, 1.85), (.75, -.1, -.65)) if s > 0 else ((-.82, .5, 2.4), (-.72, .92, 1.7), (0, .5, -.86)), leg=lambda s: ((.2, -.72, 1.15), (.22, -.86, .12), (.22, -1.18, .1)) if s > 0 else ((-.2, .25, 1.0), (-.22, 1.0, .55), (-.22, 1.16, .28))),
    sit=dict(up=-1.62, arm=lambda s: ((s * .8, -.1, .7), (s * .46, -.72, 1.02), (-s * .5, -.6, -.62)), leg=lambda s: ((s * .34, -.75, .95), (s * .3, -1.45, .1), (s * .3, -1.76, .07))))
def monster(e, pose="stand", asleep=False):
    C_ = bpy.context; rnd = random.Random(4); Pz = POSES[pose]; U = V((0, 0, Pz.get("up", 0))); H = V((0, -.22, 4.55)) + U; before = set(bpy.data.objects)
    skin = _lm("lskin", (.50, .52, .50), .38, bump=.35, c2=(.20, .21, .24)); black = _lm("lblack", (.004, .002, .003), .3); gum = _lm("lgum", (.16, .02, .03), .2); tooth = _lm("ltooth", (.86, .82, .68), .18); eyew = _lm("leye", (1.0, .97, .86), .08, em=1.3); pup = _lm("lpup", (0, 0, 0), .05)
    mb = bpy.data.metaballs.new("lismb" + pose); mb.resolution = .05; mb.render_resolution = .05; mb.threshold = .35; bo = bpy.data.objects.new("lismb" + pose, mb); F.sc.collection.objects.link(bo)
    def ball(p, r, s=(1, 1, 1)): q = mb.elements.new(type="ELLIPSOID"); q.co = p; q.radius = r * 1.55; q.size_x, q.size_y, q.size_z = s
    def limb(pts, r0, r1, n=16):
        pts = [V(p) for p in pts]; N = n * (len(pts) - 1)
        for i in range(N + 1): u = i / n; k = min(int(u), len(pts) - 2); ball(pts[k].lerp(pts[k + 1], u - k), r0 + (r1 - r0) * i / N)
    ball(H + V((0, .02, .16)), .50, (.76, .92, 1.3)); ball(H + V((0, -.03, -.22)), .42, (.86, .85, 1.0))
    for s in (-1, 1): ball(H + V((s * .24, -.25, .0)), .14); ball(H + V((s * .17, -.34, .30)), .13, (1.4, .7, .6))
    limb([H + V((0, .12, -.45)), V((0, .10, 3.55)) + U, V((0, .12, 3.1)) + U], .13, .17); limb([V((0, .12, 3.2)) + U, V((0, .05, 2.5)) + U, V((0, .05, 1.9)) + U], .33, .20)
    for s in (-1, 1):
        el, wr, fd = [V(q) for q in Pz["arm"](s)]; fd.normalize(); sd = fd.cross(V((0, -1, 0))); sd = (sd if sd.length > .2 else V((1, 0, 0))).normalized(); nn = fd.cross(sd)
        limb([V((s * .2, .1, 3.28)) + U, V((s * .62, .1, 3.2)) + U, el, wr], .15, .085)
        for f in range(4): a = (f - 1.5) * .13; limb([wr + sd * a + fd * .05, wr + sd * a * 1.7 + fd * .37 + nn * .06, wr + sd * a * 1.5 + fd * .73], .062, .050, 16)
        kn, an, toe = [V(q) for q in Pz["leg"](s)]; limb([V((s * .14, .05, 1.9)) + U, kn, an], .16, .09); limb([an + V((0, -.04, -.02)), toe], .09, .06, 8)
    bpy.ops.object.select_all(action="DESELECT"); C_.view_layer.objects.active = bo; bo.select_set(True); bpy.ops.object.convert(target="MESH"); bo = C_.object; bo.data.materials.append(skin); bo.data.polygons.foreach_set("use_smooth", [True] * len(bo.data.polygons))
    def ico(p, s, m, seg=4): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=seg, radius=1, location=p); o = C_.object; o.scale = s; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
    for s in (-1, 1):  # ears: big ribbed bowls
        vs, fs = [], []; n, k = 28, 9
        for j in range(k + 1):
            for i in range(n): a = 2 * math.pi * i / n; r = j / k; x = math.cos(a) * r * .34; up = max(0, math.sin(a)); x *= 1 - .55 * up ** 2; z = math.sin(a) * r * ((1.25 + .10 * math.sin(a * 23) * r) if math.sin(a) > 0 else .40); d = .24 * (1 - r ** 2) - .05 * math.cos(r * 16) * (.3 + r * .6) * .5; vs.append((x, d, z))
        for j in range(k): fs += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        me = bpy.data.meshes.new("ear"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("ear", me); F.sc.collection.objects.link(o); me.materials.append(skin); o.location = H + V((s * .56, .10, .16)); o.rotation_euler = (.12, s * .42, s * .50)
        m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .05; m = o.modifiers.new("u", "SUBSURF"); m.levels = m.render_levels = 1; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    C_.view_layer.update()
    def surf(x, z): ok, p, n, _ = bo.ray_cast(V((x, -4, z)), V((0, 1, 0))); return (p, n) if ok else (V((x, H.y - .3, z)), V((0, -1, 0)))
    W = .40; arc = lambda u: (u * W, H.z - .34 + .40 * abs(u) ** 2.0); lip = lambda u: .125 * (1 - abs(u) ** 3) + .006; vs = []; fs = []; n = 60
    for i in range(n + 1):
        u = -1 + 2 * i / n; x, z = arc(u); h = lip(u); vs += [surf(x, z + t * h)[0] + V((0, -.012, 0)) for t in (-1, -.5, 0, .5, 1)]
    for i in range(n): fs += [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for j in range(4)]
    me = bpy.data.meshes.new("m"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("m", me); F.sc.collection.objects.link(o); me.materials.append(black); nT = 17
    for row in (1, -1):
        for i in range(nT):
            k = .5 if row < 0 else 0; u = -.86 + 1.72 * (i + k) / (nT - .5); x, z = arc(u); h = lip(u); L = h * rnd.uniform(.93, 1.03); w = W * 1.72 / nT * (1 - .35 * abs(u) ** 3) * rnd.uniform(.90, .98); p, nn = surf(x, z + row * L * .5)
            t_ = box(p + V((0, -.012 + rnd.uniform(-.008, .004), 0)), (w, .05, L), tooth, rot=(0, rnd.uniform(-.06, .06), math.atan2(nn.x, -nn.y)), bevel=.016); t_.data.polygons.foreach_set("use_smooth", [True] * 6)
    for row in (1, -1):  # one smooth lip
        cu = bpy.data.curves.new("l", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .021; cu.bevel_resolution = 3; sp = cu.splines.new("POLY"); sp.points.add(48)
        for i in range(49): u = -1 + i / 24; x, z = arc(u); q = surf(x, z + row * lip(u))[0]; sp.points[i].co = (q.x, q.y - .018, q.z, 1); sp.points[i].radius = 1 - .6 * abs(u) ** 4
        o = bpy.data.objects.new("l", cu); F.sc.collection.objects.link(o); cu.materials.append(gum)
    X.setdefault("liseyes", {})[e.name] = []
    for s in (-1, 1):  # deep dark sockets, small round staring eyes (asleep: a lid)
        p, _n = surf(s * .185, H.z + .17); ico(p + V((0, .015, 0)), (.135, .05, .150), black, 3)
        if asleep: ico(p + V((0, -.005, 0)), (.125, .05, .14), _lm("llid", (.42, .44, .43), .5), 3); cyl(p + V((-.08, -.07, -.02)), p + V((.08, -.07, -.02)), .012, .012, black, 6)
        else: X["liseyes"][e.name] += [ico(p + V((0, -.035, 0)), (.074, .05, .078), eyew, 3), ico(p + V((0, -.083, 0)), (.019, .008, .021), pup, 2)]
    for o in bpy.data.objects:
        if o not in before:
            link(o)
            if o.parent is None: o.parent = e
    return e
# ---------------------------------------------------------------- props
_props0 = VW.build_props
def build_props():
    _props0()
    def col(n): F.CUR[0] = n; e = F.empty(n, (0, 0, -60)); link(e); X[n] = e; return e
    for n, p in (("lis", "stand"), ("lisglass", "glass"), ("liscow", "cow"), ("lisrun", "run")): monster(col(n), p)
    monster(col("lissit"), "sit", asleep=True)
    # the thing behind it: never more than a shape and two dots
    e = col("thing"); bk = _lm("lvoid", (.003, .003, .006), 1.0); bk.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
    for c, r_, sd in (((0, 0, 4.3), (1.8, 1.2, 4.5), 3), ((0, -.2, 8.6), (1.25, 1.05, 1.4), 5), ((-1.7, 0, 6.9), (1.1, .9, 1.2), 7), ((1.7, 0, 6.9), (1.1, .9, 1.2), 8), ((-2.3, -.1, 4.2), (.55, .6, 2.9), 9), ((2.3, -.1, 4.2), (.55, .6, 2.9), 10)): blob(c, r_, bk, sd, e, .22, 3)
    X["thingeyes"] = [_glow((sx * .34, -1.36, 8.75), .08, "#fff2c0", 6.0, e) for sx in (-1, 1)]
    # the flashlight, and its beam (a real spot light inside a faint cone of dust)
    e = col("torch"); cyl((0, .3, 0), (0, -.18, 0), .12, .12, M("#f0b61e", rough=.4, var=.04), 12, e); cyl((0, -.18, 0), (0, -.44, 0), .13, .2, M("#2a2f44", rough=.4, var=.03), 12, e); X["torchlens"] = _glow((0, -.45, 0), (.17, .03, .17), "#fff6d8", 9.0, e)
    e = col("cone"); cm = bpy.data.materials.new("lbeam"); cm.use_nodes = True; t = cm.node_tree; [t.nodes.remove(q) for q in list(t.nodes)]; o_ = t.nodes.new("ShaderNodeOutputMaterial"); mx = t.nodes.new("ShaderNodeMixShader"); tr = t.nodes.new("ShaderNodeBsdfTransparent"); em = t.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (1.0, .93, .72, 1); em.inputs[1].default_value = 1.0; mx.inputs[0].default_value = .02; t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(em.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o_.inputs[0]); X["conemix"] = mx
    for k_, v_ in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"), ("use_backface_culling", False)):
        try: setattr(cm, k_, v_)
        except Exception: pass
    n = 28; vs = [(0, 0, 0)] + [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), -1) for i in range(n)]; X["conem"] = mesh(vs, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], cm, True, parent=e); X["conem"].visible_shadow = False
    X["beam"] = F.light("SPOT", (0, 0, 0), 0, "#fff1c8", .06, spot=40); X["beam"].parent = e; X["beam"].rotation_euler = (0, 0, 0); X["beam"].data.spot_blend = .35
    X["beamfill"] = F.light("POINT", (0, 0, 0), 0, "#fff1c8", .6, shadow=False); X["beamfill"].parent = None
    # a little speech bubble for the words the Listener repeats
    e = col("say"); X["sayo"] = box((0, .05, 0), (1, .06, 1), M("#1c1a22", var=.02, fogon=False), bevel=.12, parent=e); X["sayb"] = box((0, 0, 0), (1, .08, 1), M("#ffffff", emit=1.0, var=0, fogon=False), bevel=.12, parent=e); X["sayt"] = text("Run.", (0, -.07, 0), .62, M("#1c1a22", var=0, fogon=False), ext=.012); X["sayt"].parent = e
    X["sayq"] = mesh([(-.25, 0, -.4), (.15, 0, -.4), (-.45, 0, -.95)], [(0, 1, 2)], M("#ffffff", emit=1.0, var=0, fogon=False), parent=e); [setattr(o, "visible_shadow", False) for o in e.children]
    F.CUR[0] = None
VW.build_props = build_props
def reset():
    """before every frame: all lamps burn, the house is lit, nothing is missing"""
    if "lamps" in X: lamps(); X["stars"].location.z = 0; X["porchl"].data.energy = 900; X["porchg"].scale = (.24, .24, .3); X["inl"].data.energy = 1600; X["bakel"].data.energy = 2600
    if "hl" in X: home(True); X["bolt"].rotation_euler = (0, 0, 0)
    if "fire" in X: a = X.get("abs", 0); [setattr(o, "scale", (1 + .12 * math.sin(a * (9 + 2 * q) + q), 1, 1 + .2 * math.sin(a * (11 + 3 * q) + 2 * q))) for q, o in enumerate(X["fire"])]; X["ovenl"].data.energy = 9000 * (1 + .1 * math.sin(a * 13) + .06 * math.sin(a * 23))
    if "beam" in X: X["beam"].data.energy = 0; X["beamfill"].data.energy = 0
