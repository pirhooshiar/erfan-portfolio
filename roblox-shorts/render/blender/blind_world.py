"""In this world, everyone went blind. Same kids and light as gone_world. New here: the corner store twice (how Mikey imagines it, and how it really is: wet, melting, dark), the soda fridge with the writing on its glass, and the Cashier (blind_monster.py)"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from mathutils import Vector as V, noise
import gone_world as GW, villain_world as VW, sold_space as SP, sold_new, real_sets as RS, film as F
from gone_world import T, X, E, box, cyl, blob, mesh, picture, lathe, ring, tube, FT, rad, C, SN, PI, sol, light, text
BX, BM = 3600, 3800  # the store he imagines / the real one
CT = dict(x0=-4.5, x1=6.5, y=2.6, z=3.05)  # the counter
FY = -13.2  # the fridge glass
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts")
def ft(n, z): from PIL import ImageFont; return ImageFont.truetype(os.path.join(FD, n + "-Regular.ttf"), int(z))
def fit(n, s, w, h):  # the biggest size of a word that fits
    z = h
    while z > 8 and (ft(n, z).getbbox(s)[2] - ft(n, z).getbbox(s)[0] > w or ft(n, z).getbbox(s)[3] - ft(n, z).getbbox(s)[1] > h): z *= .95
    return ft(n, z)
def pic(n, im, rough=.4, emit=0):  # a picture as a surface (uv)
    f = RS.save("bl_" + n, np.asarray(im.convert("RGB"), np.float32)); m = bpy.data.materials.new("bl_" + n); m.use_nodes = True; t = m.node_tree; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f) if isinstance(f, str) else f; b = t.nodes["Principled BSDF"]; t.links.new(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .5
    if emit: t.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def art(w, h, c1, c2, word, font, ink="#fff6e0", edge="#2a1410", food=None, sub="", rays=True, seed=0, S=2):
    """one package front: a two-colour ground with rays, a big outlined brand word, a drawing of the food, a small line"""
    w, h = w * S, h * S; y = np.linspace(0, 1, h)[:, None, None]; im = Image.fromarray((np.array(hx(c1)) * (1 - y) + np.array(hx(c2)) * y).repeat(w, 1).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA"); cx, cy = w / 2, h * .68
    if rays: [d.polygon([(cx, cy), (cx + 3 * h * C(a), cy + 3 * h * SN(a)), (cx + 3 * h * C(a + .17), cy + 3 * h * SN(a + .17))], fill=(255, 255, 255, 34)) for a in [2 * PI * k / 18 for k in range(18)]]
    r = random.Random(seed); u = min(w, h) * .30
    def ell(x, y, a, b, f, o=None): d.ellipse((cx + x * u - a * u, cy + y * u - b * u, cx + x * u + a * u, cy + y * u + b * u), fill=f, outline=o, width=max(2, int(u * .05)))
    if food == "chips": [ell(r.uniform(-1, 1), r.uniform(-.5, .6), .42, .30, (250, 205, 90), (190, 120, 30)) for _ in range(9)]
    if food == "bowl":
        for k in range(7): d.arc((cx - u + k * .22 * u, cy - .75 * u, cx - .3 * u + k * .22 * u, cy + .1 * u), 180, 360, fill=(255, 226, 140), width=int(.10 * u))
        d.pieslice((cx - 1.15 * u, cy - 1.0 * u, cx + 1.15 * u, cy + 1.0 * u), 0, 180, fill=(250, 246, 236), outline=(120, 40, 30), width=int(.05 * u)); d.line([(cx + .3 * u, cy), (cx + 1.2 * u, cy - 1.1 * u)], fill=(120, 70, 30), width=int(.07 * u)); d.line([(cx + .5 * u, cy), (cx + 1.35 * u, cy - .95 * u)], fill=(120, 70, 30), width=int(.07 * u))
    if food == "cookie": ell(0, 0, .92, .92, (206, 140, 70), (130, 76, 30)); [ell(.7 * C(a) * q, .7 * SN(a) * q, .13, .12, (70, 36, 20)) for a, q in [(k * 1.1, .35 + .22 * (k % 4)) for k in range(11)]]
    if food == "cat": d.polygon([(cx - .8 * u, cy - .1 * u), (cx - .72 * u, cy - 1.1 * u), (cx - .1 * u, cy - .6 * u)], fill=(120, 122, 132)); d.polygon([(cx + .8 * u, cy - .1 * u), (cx + .72 * u, cy - 1.1 * u), (cx + .1 * u, cy - .6 * u)], fill=(120, 122, 132)); ell(0, 0, .88, .74, (140, 142, 152)); [ell(q * .36, -.05, .13, .18, (250, 220, 70)) for q in (-1, 1)]; [ell(q * .36, -.05, .05, .15, (20, 20, 24)) for q in (-1, 1)]; ell(0, .24, .09, .06, (230, 130, 140))
    if food == "fruit": ell(-.42, .1, .55, .55, (226, 60, 44), (140, 24, 20)); ell(.46, .16, .50, .50, (250, 160, 40), (190, 100, 14)); ell(-.58, -.12, .12, .09, (255, 190, 180)); d.line([(cx - .4 * u, cy - .4 * u), (cx - .2 * u, cy - .9 * u)], fill=(90, 56, 26), width=int(.07 * u))
    if food == "star": P_ = [(cx + u * (1 if k % 2 == 0 else .46) * SN(PI * k / 5), cy - u * (1 if k % 2 == 0 else .46) * C(PI * k / 5)) for k in range(10)]; d.polygon(P_, fill=(255, 220, 80), outline=(180, 110, 10))
    if food == "milk": d.rounded_rectangle((cx - .5 * u, cy - .9 * u, cx + .5 * u, cy + .9 * u), .1 * u, fill=(250, 250, 246), outline=(60, 90, 150), width=int(.05 * u)); d.rectangle((cx - .5 * u, cy - .1 * u, cx + .5 * u, cy + .5 * u), fill=(90, 150, 220))
    f = fit(font, word, w * .86, h * .30); d.text((w / 2, h * .22), word, font=f, anchor="mm", fill=ink, stroke_width=max(2, int(h * .018)), stroke_fill=edge)
    if sub: f = fit("LilitaOne", sub, w * .7, h * .075); q = d.textbbox((w / 2, h * .94), sub, font=f, anchor="mm"); d.rounded_rectangle((q[0] - h * .03, q[1] - h * .014, q[2] + h * .03, q[3] + h * .014), h * .03, fill=edge); d.text((w / 2, h * .94), sub, font=f, anchor="mm", fill=ink)
    return im
def front(n, m, c, w, h, d, puff=0.0):  # a package: the picture on the front, its colour on the sides; puff = a pillow bag
    vs, fs, uv = [], [], []; K = 1 if not puff else 8; x, y = w / 2, d / 2
    if not puff:
        vs = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)]; fs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]; uv = [((0, 0), (1, 0), (1, 1), (0, 1))] * 5
    else:
        g = lambda i, j, s: ((-x + w * i / K) * (1 - .05 * SN(PI * j / K)), s * y * (SN(PI * i / K) * SN(PI * j / K)) ** .45, h * j / K)
        for s in (-1, 1):
            k0 = len(vs); vs += [g(i, j, s) for j in range(K + 1) for i in range(K + 1)]
            for j in range(K):
                for i in range(K): q = [k0 + j * (K + 1) + i, k0 + j * (K + 1) + i + 1, k0 + (j + 1) * (K + 1) + i + 1, k0 + (j + 1) * (K + 1) + i]; t = [(i / K, j / K), ((i + 1) / K, j / K), ((i + 1) / K, (j + 1) / K), (i / K, (j + 1) / K)]; fs.append(tuple(q if s < 0 else q[::-1])); uv.append(t if s < 0 else t[::-1])
    me = bpy.data.meshes.new(n); me.from_pydata(vs, [], fs); me.materials.append(m); me.materials.append(sol("ct" + n, c, .45, var=.03)); U = me.uv_layers.new()
    for p in me.polygons: p.material_index = 0 if puff or p.index == 0 else 1; [setattr(U.data[l], "uv", q) for l, q in zip(p.loop_indices, uv[p.index])]
    if puff: me.polygons.foreach_set("use_smooth", [True] * len(fs))
    me["w"] = w; return me
def put(me, loc, rz=0, s=1, P=None): o = bpy.data.objects.new(me.name, me); o.location = loc; o.rotation_euler = (0, 0, rad(rz)); o.scale = (s,) * 3; F.sc.collection.objects.link(o); F.link(o); o.parent = P; return o
BP = [(0, 0), (.27, 0), (.31, .05), (.31, .30), (.285, .36), (.285, .74), (.31, .80), (.31, .92), (.22, 1.16), (.115, 1.36), (.105, 1.56)]
CP = [(0, 0), (.25, 0), (.28, .03), (.28, .05), (.27, .07), (.27, .76), (.28, .78), (.28, .81), (.25, .83), (.24, .80), (0, .80)]
def turned(name, prof, m, n=28):
    vs = [(r * C(2 * PI * k / n), r * SN(2 * PI * k / n), z) for r, z in prof for k in range(n)]; fs = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(prof) - 1) for k in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.polygons.foreach_set("use_smooth", [True] * len(fs)); me.materials.append(m); return me
def band(name, m, r=.292, z0=.36, z1=.74, n=28, rep=2):  # the printed label round a bottle or a can, the word twice
    vs = [(r * C(2 * PI * k / n), r * SN(2 * PI * k / n), z) for z in (z0, z1) for k in range(n + 1)]; fs = [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); uv = me.uv_layers.new()
    for p in me.polygons: k = p.index; u0 = (rep * k / n) % 1; u1 = u0 + rep / n; [setattr(uv.data[l], "uv", q) for l, q in zip(p.loop_indices, ((u0, 0), (u1, 0), (u1, 1), (u0, 1)))]
    me.polygons.foreach_set("use_smooth", [True] * n); me.materials.append(m); return me
def sodalabel(c, c2, w=420, h=250, S=2):  # our soda: GLUG
    im = art(w, h, c, c2, "", "LilitaOne", rays=True, S=S); d = ImageDraw.Draw(im, "RGBA"); w, h = w * S, h * S; [d.ellipse((x * w - q * h, y * h - q * h, x * w + q * h, y * h + q * h), outline=(255, 255, 255, 150), width=5) for x, y, q in ((.08, .7, .07), (.16, .25, .05), (.90, .3, .07), (.84, .78, .05), (.94, .62, .03))]; d.text((w / 2, h * .50), "GLUG", font=fit("TitanOne", "GLUG", w * .72, h * .55), anchor="mm", fill="#fffaf0", stroke_width=12, stroke_fill="#2a0d0a"); d.rectangle((0, 0, w, h * .05), fill="#fff4d8"); d.rectangle((0, h * .95, w, h), fill="#fff4d8"); return im
SODA = (("#e5281c", "#a30f14", (.16, .018, .010)), ("#36b24a", "#0f7030", (.02, .15, .035)), ("#ff9a1a", "#d85a06", (.42, .13, .01)), ("#7a46d0", "#3c1c8c", (.07, .02, .20)))
def bottles():
    R_ = []
    for i, (c, c2, q) in enumerate(SODA):
        m = bpy.data.materials.new(f"soda{i}"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*q, 1); b.inputs["Roughness"].default_value = .05; b.inputs["Coat Weight"].default_value = 1; b.inputs["Emission Color"].default_value = (*q, 1); b.inputs["Emission Strength"].default_value = .35; L = pic(f"glug{i}", sodalabel(c, c2), .3)
        R_.append((turned(f"bot{i}", BP, m), band(f"botl{i}", L), turned(f"botc{i}", [(0, 1.66), (.13, 1.66), (.14, 1.63), (.14, 1.50), (.11, 1.50)], sol(f"scap{i}", c, .3, var=.02)), turned(f"can{i}", CP, sol("alu", "#c8ccd2", .25, metal=.8, var=.03)), band(f"canl{i}", L, .276, .08, .75)))
    return R_
def bottle(B, i, loc, P=None, s=1, rz=-90): return [put(me, loc, rz, s, P) for me in B[i % 4][:3]]
def can(B, i, loc, P=None, s=1, rz=-90): return [put(me, loc, rz, s, P) for me in B[i % 4][3:]]
PK = (("crunch", .92, 1.25, .42, "#ffc51c", "#f08a0c", "CRUNCHO", "Bangers", "chips", "CHEESE CHIPS", 1), ("hotch", .92, 1.25, .42, "#f2402c", "#a8121c", "BLAZERS", "Bangers", "chips", "EXTRA HOT", 1), ("sour", .92, 1.25, .42, "#4cc06a", "#14804a", "RIPPLES", "TitanOne", "chips", "SOUR CREAM", 1),
      ("nood", .95, .95, .7, "#ff6a3a", "#c62a1c", "OODLES", "TitanOne", "bowl", "NOODLE CUP", 0), ("oat", .95, 1.40, .5, "#4aa8ee", "#1c5cb0", "MOONIES", "LilitaOne", "star", "OAT CEREAL", 0), ("loop", .95, 1.40, .5, "#ff7ab0" if 0 else "#ff9a3a", "#e0561c", "FRUTOS", "BowlbyOne", "fruit", "FRUIT CEREAL", 0), ("cookie", 1.15, .80, .5, "#6a4ad0", "#34208a", "Chunkies", "Pacifico", "cookie", "CHOCO COOKIES", 0), ("catf", 1.0, 1.15, .6, "#2cc0b4", "#0c7a7c", "WHISKR", "LilitaOne", "cat", "CAT FOOD", 0), ("milk", .68, 1.20, .68, "#eaf4fb", "#a8cdea", "MOO", "TitanOne", "milk", "FRESH MILK", 0), ("cook2", 1.15, .70, .5, "#f6e2b4", "#e0b060", "Nana's", "Lobster", "cookie", "BUTTER BISCUITS", 0))
def packs():
    K = []
    for i, (n, w, h, d, c, c2, s, f, food, sub, puff) in enumerate(PK): dark = n in ("milk", "cook2"); K.append(front(n, pic(n, art(int(300 * w), int(300 * h), c, c2, s, f, "#c8281c" if dark else "#fffaf0", "#fffaf0" if dark else "#2a1410", food, sub, seed=i), .22 if puff else .38), c2, w, h, d, puff))
    return K
def tags(loc, n, step, along, rz, P=None, seed=1):  # white price cards along a shelf edge
    r = random.Random(seed); ms = []
    for p in ("1.00", "2.00", "3.50", "0.75"):
        k = "tag" + p
        if "bl_" + k in bpy.data.materials: ms.append(bpy.data.materials["bl_" + k]); continue
        im = Image.new("RGB", (240, 110), "#fffdf4"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 240, 22), fill="#e23a26"); d.text((120, 68), "$" + p, font=ft("LilitaOne", 66), anchor="mm", fill="#1c1a22"); ms.append(pic(k, im, .5))
    for i in range(n):
        m = r.choice(ms); me = bpy.data.meshes.get("tg" + m.name)
        if not me: me = front("tg" + m.name, m, "#fffdf4", .52, .24, .03)
        put(me, [loc[q] + along[q] * step * i for q in range(3)], rz, 1, P)
def poster(n, im, w, h, loc, rz=0): D = E("bpo_" + n, loc); D.rotation_euler = (0, 0, rad(rz)); picture("bpo1_" + n, im, w, h, D, (0, -.05, 0), .08); box((0, .02, 0), (w + .22, .08, h + .22), sol("bfrm", "#5a3420", .4, var=.03), bevel=.03, parent=D); return D
# ---------------------------------------------------------------- the store
def build_store(G, name, melt):
    F.CUR[0] = name; r = random.Random(4); before = set(bpy.data.objects); st = sol("chrome", "#b9c0c8", .22, metal=.85, var=.03)
    n = 2048; h = n // 4; im = Image.new("RGB", (n, n), "#fbf3df"); d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4): k = 1 + .035 * r.uniform(-1, 1); c = tuple(int(min(255, v * k)) for v in hx("#fbf3df" if (i + j) % 2 else "#e2493a")); d.rectangle((i * h, j * h, i * h + h, j * h + h), fill=c)
    bm = Image.new("L", (n, n), 235); e = ImageDraw.Draw(bm); [(q.line((k * h, 0, k * h, n), fill=c, width=w_), q.line((0, k * h, n, k * h), fill=c, width=w_)) for k in range(5) for q, c, w_ in ((d, "#a08c70", 8), (e, 70, 14))]
    FL = RS.mat("b_floor", RS.save("b_floor", np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32)), 6.4, RS.save("b_floor_b", np.asarray(bm.filter(ImageFilter.GaussianBlur(3)), np.float32)), (.07, .16), .35, spec=.6)
    im = Image.new("RGB", (1024, 1024), "#f8f4ea"); d = ImageDraw.Draw(im); [d.point((r.randrange(1024), r.randrange(1024)), fill="#cfc8b8") for _ in range(26000)]; bm = Image.new("L", (1024, 1024), 220); e = ImageDraw.Draw(bm); [(d.rectangle((i * 512, j * 512, i * 512 + 511, j * 512 + 511), outline="#c6c9c6", width=12), e.rectangle((i * 512, j * 512, i * 512 + 511, j * 512 + 511), outline=255, width=12)) for i in range(2) for j in range(2)]
    CE = RS.mat("b_ceil", RS.save("b_ceil", np.asarray(im, np.float32)), 5.6, RS.save("b_ceil_b", np.asarray(bm, np.float32)), (.8, .8), .4, spec=.2)
    im = Image.new("RGB", (1024, 1024), "#ffdf9e"); d = ImageDraw.Draw(im); [d.rectangle((k * 128, 0, k * 128 + 63, 1024), fill="#ffd488") for k in range(8)]; WA = RS.mat("b_wall", RS.save("b_wall", np.asarray(im, np.float32)), 4.0, None, (.7, .7), spec=.25)
    TR, TD = sol("btrim", "#158a8c", .32, var=.03), sol("btrd", "#0e5e66", .32, var=.03); wd = GW.boards("bwood", "#8c4f22", "#d08f4c", 3.0, k=0); wp = GW.boards("bwood2", "#a8683a", "#e0a868", 2.4, k=6, seed=8); WH = sol("bwhite", "#fdf8ec", .35, var=.02); cr = sol("bcrm", "#ffeec6", .4, var=.02)
    box((G, -3, -.1), (28, 22, .2), FL, bevel=0); box((G, 7.3, 6), (28, .6, 12.4), WA, bevel=0); [box((G + s * 14, -3, 6), (.6, 22, 12.4), WA, bevel=0) for s in (-1, 1)]; box((G, -3, 11.6), (28, 22, .3), CE, bevel=0)
    [box((G, 6.93, z), (28, .2, q), m, bevel=.05) for z, q, m in ((.4, .8, TR), (11.15, .5, TR), (3.35, .16, TR))]; box((G, 6.96, 1.95), (28, .12, 2.7), wp, bevel=.02); [(box((G + s * 13.6, -3, .4), (.2, 22, .8), TR, bevel=.05), box((G + s * 13.6, -3, 11.15), (.2, 22, .5), TR, bevel=.05)) for s in (-1, 1)]
    # the counter: framed teal panels, a steel edge, wood top, things on it
    cx, cw, cz, cy = G + (CT["x0"] + CT["x1"]) / 2, CT["x1"] - CT["x0"], CT["z"], CT["y"]; box((cx, cy, cz / 2 - .05), (cw, 1.5, cz - .1), TR, bevel=.05); box((cx, cy, cz), (cw + .4, 2.0, .2), wd, bevel=.07); box((cx, cy - 1.0, cz - .02), (cw + .44, .06, .16), st, bevel=.02); box((cx, cy - .78, .2), (cw + .06, .1, .4), TD, bevel=.03)
    for k in range(5): x = G + CT["x0"] + 1.1 + 2.2 * k; box((x, cy - .78, 1.62), (1.98, .10, 2.05), TD, bevel=.05); box((x, cy - .83, 1.62), (1.66, .08, 1.74), wp, bevel=.04)
    P = E(name + "_reg", (G + 4.7, cy, cz + .1)); dk = sol("breg", "#2c3348", .3, var=.03); k2 = sol("breg2", "#414b68", .35, var=.03); box((0, 0, .28), (2.0, 1.4, .56), dk, bevel=.08, parent=P); box((0, -.70, .28), (1.8, .06, .40), k2, bevel=.03, parent=P); box((0, -.74, .28), (.4, .06, .08), st, bevel=.02, parent=P); o = box((0, .05, .82), (1.9, 1.1, .5), k2, bevel=.1, parent=P); o.rotation_euler = (rad(18), 0, 0)
    for i in range(12): box((-.55 + .32 * (i % 4), -.38 + .24 * (i // 3 % 3) if 0 else -.36 + .25 * (i // 4), 1.00 + .085 * (i // 4)), (.24, .18, .10), WH if i % 4 < 3 else sol("bkey", "#ff8a1c", .3, var=.02), bevel=.03, parent=P)
    cyl((0, .42, .9), (0, .42, 1.75), .09, .09, st, 14, P); box((0, .40, 1.95), (1.25, .28, .62), dk, bevel=.08, parent=P); im = Image.new("RGB", (400, 180), (8, 34, 30)); ImageDraw.Draw(im).text((200, 92), "$2.00", font=ft("LilitaOne", 130), anchor="mm", fill=(120, 255, 190)); picture(name + "_lcd", im, 1.05, .46, P, (0, .245, 1.95), 1.1)
    B, K = bottles(), packs(); cups = [(-3.9, 0), (-3.3, 1), (-2.7, 2)]
    P = E(name + "_jar", (G - 3.2, cy, cz + .1)); [(lathe([(0, .02), (.30, .02), (.34, .1), (.34, .80), (.28, .90)], sold_new.glass(), 28, P, (q * .78, 0, 0)), lathe([(0, .90), (.31, .90), (.31, 1.02), (.10, 1.08), (.08, 1.18), (0, 1.2)], (TR, wd)[q % 2], 28, P, (q * .78, 0, 0)), [SP.blob((q * .78 + r.uniform(-.18, .18), r.uniform(-.18, .18), .10 + .07 * j), (.085,) * 3, sol("cnd%d" % (j % 5), ("#ff3c3c", "#ffb81c", "#3cc86a", "#3c9cff", "#b05cff")[j % 5], .2, var=.02), 1, P, 0, 2) for j in range(10)]) for q in range(3)]
    P = E(name + "_rack", (G + 1.4, cy - .2, cz + .1)); [(box((0, .30 * k, .10 + .26 * k), (2.3, .34, .06), st, bevel=.02, parent=P), box((0, .30 * k - .17, .19 + .26 * k), (2.3, .03, .16), TR, bevel=.01, parent=P), [box((-.98 + .28 * j, .30 * k, .26 + .26 * k), (.22, .10, .36), sol("bar%d" % ((j // 2 + k) % 5), ("#e5281c", "#ffb81c", "#2c8ae0", "#36b24a", "#7a46d0")[(j // 2 + k) % 5], .25, var=.03), bevel=.03, parent=P) for j in range(8)]) for k in range(3)]
    # the back wall: three shelves full of real packages, price cards on the edges
    def row(x0, x1, at_, rz, seed):
        q = random.Random(seed); x = x0
        while x < x1 - .6:
            i = q.randrange(len(K) + 2); c = q.randint(3, 4)
            if i >= len(K):
                for _ in range(c + 1):
                    if x + .6 > x1: break
                    can(B, i, at_(x + .3), None, 1, rz - 90); can(B, i, [v + w for v, w in zip(at_(x + .3), (0, 0, .82))], None, 1, rz - 84); x += .60
            else:
                w = K[i]["w"]
                for _ in range(c):
                    if x + w > x1: break
                    put(K[i], at_(x + w / 2), rz + q.uniform(-2.5, 2.5)); x += w + .04
            x += q.uniform(.08, .2)
    for k, z in enumerate((4.35, 6.25, 8.15)):
        box((G, 6.45, z), (20.4, 1.1, .14), wd, bevel=.03); box((G, 5.89, z), (20.4, .05, .26), TR, bevel=.02); row(-10, 10, lambda x, z=z: (G + x, 6.25, z + .07), 0, 10 + k); tags((G - 9.6, 5.85, z - .12), 13, 1.6, (1, 0, 0), 0, None, k)
    [box((G + x, 6.7, 6.3), (.14, .6, 4.6), TD, bevel=.03) for x in (-10.2, -3.4, 3.4, 10.2)]
    # the side aisles
    for s in (-1, 1):
        box((G + s * 11.9, -4, 3.1), (.16, 11.4, 6.2), cr, bevel=.04); [box((G + s * 11.1, -4 + q * 5.72, 3.1), (1.75, .12, 6.2), TR, bevel=.04) for q in (-1, 1)]; box((G + s * 11.1, -4, 6.25), (1.8, 11.6, .16), TR, bevel=.05)
        for k, z in enumerate((.45, 2.35, 4.25)): box((G + s * 11.1, -4, z), (1.6, 11.3, .12), WH, bevel=.03); box((G + s * 10.28, -4, z), (.05, 11.3, .26), sol("bed", "#ffb81c", .35, var=.02), bevel=.02); row(-9.5, 1.5, lambda y, z=z, s=s: (G + s * 10.75, y, z + .06), -s * -90 if 0 else s * -90, 30 + k + 7 * (s > 0)); tags((G + s * 10.24, -9.2, z - .12), 8, 1.45, (0, 1, 0), s * -90, None, 9 + k)
    # the lamps: four long tubes in steel trays, and small lamps over the counter
    X[name + "_tubes"] = []; TM = RS.glow(name + "_tube", "#fff4de" if not melt else "#d8ffe4", 3.2 if not melt else 2.6); X[name + "_tm"] = TM
    for x in (-5.5, 5.5):
        for y in (-7.5, .2): box((G + x, y, 11.34), (5.6, 1.1, .16), WH, bevel=.04); [cyl((G + x - 2.5, y + q, 11.16), (G + x + 2.5, y + q, 11.16), .11, .11, TM, 16) for q in (-.28, .28)]; X[name + "_tubes"].append(light("AREA", (G + x, y, 10.9), 560 if not melt else 300, "#fff1da" if not melt else "#bfe8cf", 4.0, (G + x, y, 0)))
    for x in (-3.4, 1.0, 5.4)[::1 if not melt else 2]: cyl((G + x, cy - .2, 9.1), (G + x, cy - .2, 11.5), .035, .035, dk, 8); lathe([(.10, .62), (.18, .58), (.30, .36), (.72, .04), (.74, 0), (.68, 0), (.26, .32), (.08, .5)], TR, 36, None, (G + x, cy - .2, 8.5)); SP.blob((G + x, cy - .2, 8.62), (.24, .24, .24), TM, 1, None, 0, 3); q = light("SPOT", (G + x, cy - .2, 8.5), 260 if not melt else 40, "#ffd9a0", .3, (G + x, cy - .2, 0)); X[name + "_tubes"].append(q)
    # the door with the street behind it, a mat, posters, a clock, a gumball machine, a plant, a mop
    wx = G - 13.55; box((wx, 3.3, 4.2), (.14, 3.9, 8.4), TR, bevel=.05); im = Image.fromarray((np.linspace(0, 1, 512)[:, None, None] * np.array((255, 246, 222)) + (1 - np.linspace(0, 1, 512)[:, None, None]) * np.array((110, 196, 246))).repeat(256, 1).astype(np.uint8)); d = ImageDraw.Draw(im); [d.rectangle((a, 512 - q, a + 60, 512), fill=c) for a, q, c in ((0, 250, "#e8905a"), (62, 320, "#f6d08a"), (126, 210, "#5aa8a0"), (190, 280, "#d8604a"))]; [d.rectangle((a + x, 512 - q + y, a + x + 14, 512 - q + y + 20), fill="#dff2fa") for a, q in ((0, 250), (62, 320), (126, 210), (190, 280)) for x in (10, 36) for y in range(16, q - 60, 40)]; d.rectangle((0, 470, 256, 512), fill="#8a8c94"); D = E(name + "_day", (wx + .12, 3.3, 4.6)); D.rotation_euler = (0, 0, rad(90)); picture(name + "_day1", im.filter(ImageFilter.GaussianBlur(2.2)), 3.1, 6.6, D, (0, 0, 0), 1.1 if not melt else .12); cyl((wx + .3, 2.0, 3.4), (wx + .3, 2.0, 5.2), .06, .06, st, 12); box((G - 11.6, 3.3, .04), (2.6, 3.4, .08), sol("bmat", "#4a2f24", .9, var=.1), bevel=.03)
    pm = art(360, 480, "#ffcf3c", "#f2702c", "GLUG", "TitanOne", "#e5281c", "#fff6e0", None, "DRINK MORE!", S=2); d = ImageDraw.Draw(pm); W_, H_ = pm.size; d.rounded_rectangle((W_ * .38, H_ * .44, W_ * .62, H_ * .86), 40, fill="#c81c18", outline="#4a0c0a", width=8); d.rectangle((W_ * .45, H_ * .35, W_ * .55, H_ * .45), fill="#c81c18", outline="#4a0c0a", width=8); d.rectangle((W_ * .44, H_ * .32, W_ * .56, H_ * .36), fill="#fff6e0", outline="#4a0c0a", width=6); d.rectangle((W_ * .38, H_ * .56, W_ * .62, H_ * .72), fill="#fff6e0"); d.text((W_ * .5, H_ * .64), "GLUG", font=ft("TitanOne", 58), anchor="mm", fill="#e5281c")
    poster(name + "g", pm, 2.5, 3.3, (G + 13.55, 4.4, 7.0), -90); P2 = art(360, 480, "#58c4f0", "#1c6ab8", "LOST CAT", "LilitaOne", "#fffaf0", "#10305a", "cat", "HAS A BANDAID", S=2); poster(name + "c", P2, 1.7, 2.2, (G - 13.5, -.1, 7.2), 90)
    D = E(name + "_clk", (G + 11.9, 6.9, 8.6)); cyl((0, 0, 0), (0, -.16, 0), .95, .95, TR, 40, D); cyl((0, -.15, 0), (0, -.19, 0), .82, .82, WH, 40, D); [box((.66 * SN(a), -.20, .66 * C(a)), (.05, .03, .14), dk, a, .01, D) if 0 else None for a in ()]; [SP.blob((.66 * SN(PI * k / 6), -.20, .66 * C(PI * k / 6)), (.045, .02, .045), dk, 1, D, 0, 2) for k in range(12)]; tube([(0, -.22, 0), (.30, -.22, .28)], .035, dk, D, 8); tube([(0, -.22, 0), (-.10, -.22, .60)], .025, dk, D, 8)
    P = E(name + "_gum", (G - 8.4, 5.4, 0)); lathe([(0, 0), (.75, 0), (.72, .12), (.2, .25), (.16, 2.0), (.5, 2.15), (.62, 2.9), (.5, 3.0), (0, 3.0)], sol("gumr", "#e5281c", .2, var=.02), 40, P); [SP.blob((.50 * C(i * 2.4) * (1 - (j / 5) ** 3) ** .5, .50 * SN(i * 2.4) * (1 - (j / 5) ** 3) ** .5, 3.18 + .2 * j), (.14,) * 3, bpy.data.materials["g_cnd%d" % ((i + j) % 5)] if "g_cnd0" in bpy.data.materials else WH, 1, P, 0, 2) for j in range(4) for i in range(11)]; SP.blob((0, 0, 3.72), (.80, .80, .80), sold_new.glass(), 1, P, 0, 4); lathe([(.3, 4.40), (.34, 4.52), (.1, 4.62), (0, 4.64)], bpy.data.materials["g_gumr"], 30, P)
    if not melt:
        s_ = E("bsign", (G, 5.55, 10.15)); im = Image.new("RGB", (1900, 360), "#d8301f"); d = ImageDraw.Draw(im); [d.rectangle((k * 100, 0, k * 100 + 49, 360), fill="#e23a28") for k in range(19)]; d.rounded_rectangle((18, 18, 1882, 342), 50, outline="#fff0cc", width=12); d.text((950, 170), "Trevor's Corner Store", font=fit("Lobster", "Trevor's Corner Store", 1640, 200), anchor="mm", fill="#fff6dc", stroke_width=8, stroke_fill="#7a100c"); picture("bsign1", im, 10.4, 1.96, s_, (0, -.12, 0), .45); box((0, .05, 0), (10.8, .24, 2.3), wd, bevel=.07, parent=s_)
        light("AREA", (G - 12.4, 3.3, 6), 900, "#ffe6b8", 4, (G, -3, 1)); cyl((G - 12.2, 6.1, 0), (G - 12.2, 6.1, 1.1), .55, .72, sol("bpot", "#e06a3a", .5, var=.04), 30); GW.SR.leaves("bplant", [((G - 12.2, 6.1, 2.3), (1.0, .8, 1.3))], 700, None, 3, .30, ("#2c7a34", "#4caa44", "#7cc858")) if 0 else [SP.blob((G - 12.2 + .5 * C(k * 1.3), 6.1 + .35 * SN(k * 1.3), 1.5 + .28 * k), (.5, .4, .5), sol("bleaf%d" % (k % 2), ("#3c9a44", "#62b850")[k % 2], .5), 1, None, .15, 3) for k in range(6)]
    if melt: melted(G, name, [o for o in bpy.data.objects if o not in before])
    F.CUR[0] = None
# ---------------------------------------------------------------- melting it
def sag(p, G, k=1.0):  # where a point of the store ends up when everything runs
    x, y, z = p.x - G, p.y, p.z; h = max(0, min(1, z / 11)); q = noise.noise((x * .16, y * .16, z * .10)); w = noise.noise((x * .45 + 7, y * .45, z * .22)); lo = max(0, noise.noise((x * .5, y * .5, 3.7)))
    return V((p.x + k * (1.5 * q + .45 * w) * h ** .6, p.y + k * .5 * w * h, p.z - k * (1.6 * lo * h + .5 * abs(q) * h)))
WET = {}
def wet(m, tint=(.34, .42, .36), rough=.10):
    if m.name in WET: return WET[m.name]
    w = m.copy(); WET[m.name] = WET[w.name] = w; b = w.node_tree.nodes.get("Principled BSDF"); t = w.node_tree
    if not b or b.inputs["Emission Strength"].default_value > .5: return w
    i = b.inputs["Base Color"]; c = t.nodes.new("ShaderNodeMix"); c.data_type = "RGBA"; c.blend_type = "MULTIPLY"; c.inputs[0].default_value = 1
    if i.links: t.links.new(i.links[0].from_socket, c.inputs[6])
    else: c.inputs[6].default_value = i.default_value
    c.inputs[7].default_value = (*tint, 1); t.links.new(c.outputs[2], i); [t.links.remove(l) for l in list(b.inputs["Roughness"].links)]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .8
    g = t.nodes.new("ShaderNodeNewGeometry"); nz = t.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .9; nz.inputs["Detail"].default_value = 3; mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, .35); t.links.new(g.outputs["Position"], mp.inputs[0]); t.links.new(mp.outputs[0], nz.inputs["Vector"]); bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .5; t.links.new(nz.outputs[0], bp.inputs["Height"]); t.links.new(bp.outputs[0], b.inputs["Normal"]); return w
def goo():  # dark soda that has gone thick
    m = bpy.data.materials.get("b_goo")
    if m: return m
    m = bpy.data.materials.new("b_goo"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.030, .010, .006, 1); b.inputs["Roughness"].default_value = .04; b.inputs["Specular IOR Level"].default_value = .9; b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .03; return m
def warp(o, G, k=1.0, step=.7):
    me = o.data
    if me.users > 1: o.data = me = me.copy()
    L = max(o.dimensions) if o.type == "MESH" else 0; bm = bmesh.new(); bm.from_mesh(me); mw = o.matrix_world.copy()
    if L > 1.4:
        for _ in range(5):
            es = [e for e in bm.edges if (mw @ e.verts[0].co - mw @ e.verts[1].co).length > step]
            if not es: break
            bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True)
    iw = mw.inverted()
    for v in bm.verts: v.co = iw @ sag(mw @ v.co, G, k)
    bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
def drip(x, y, z, l, r, P=None, m=None):  # a hanging drop: thin neck, fat end
    pr = [(r * 1.9, 0), (r * 1.0, -.10 * l), (r * .42, -.30 * l), (r * .30, -.62 * l), (r * .55, -.80 * l), (r * .72, -.90 * l), (r * .5, -.97 * l), (0, -l)]; me = turned("drip", pr, m or goo(), 14); o = put(me, (x, y, z), 0, 1, P); return o
def melted(G, name, objs):
    bpy.context.view_layer.update()
    for o in objs:
        if o.type != "MESH": continue
        for sl in o.material_slots:
            if sl.material: sl.material = wet(sl.material)
        warp(o, G)
    r = random.Random(11); D = []; dn = lambda x, y, z: sag(V((G + x, y, z)), G)
    for i in range(70): x, y = r.uniform(-12, 12), r.uniform(-12, 6.6); p = dn(x, y, 11.45); D.append((drip(p.x, p.y, p.z + .1, r.uniform(.7, 3.0), r.uniform(.07, .17)), r.uniform(0, 9), r.uniform(.5, 1.1)))
    for i in range(24): x = r.uniform(CT["x0"], CT["x1"]); p = dn(x, CT["y"] - 1.02, CT["z"] - .02); D.append((drip(p.x, p.y, p.z, r.uniform(.4, 1.7), r.uniform(.05, .11)), r.uniform(0, 9), r.uniform(.5, 1.1)))
    for z in (4.6, 6.5, 8.4):
        for i in range(20): x = r.uniform(-9.5, 9.5); p = dn(x, 5.98, z - .05); D.append((drip(p.x, p.y, p.z, r.uniform(.3, 1.5), r.uniform(.05, .10)), r.uniform(0, 9), r.uniform(.5, 1.1)))
    for s in (-1, 1):
        for i in range(34): z = r.choice((.5, 2.3, 4.1)); p = dn(s * 10.12, r.uniform(-8.8, 1.8), z - .05); D.append((drip(p.x, p.y, p.z, min(z - .05, r.uniform(.3, 1.4)), r.uniform(.05, .10)), r.uniform(0, 9), r.uniform(.5, 1.1)))
    X["bdrips"] = D; GW_ = goo()
    def puddle(x, y, a, b, sd):  # soda on the floor, a soft thick rim
        N = 64; R0 = [1 + .30 * noise.noise((2.2 * C(2 * PI * k / N), 2.2 * SN(2 * PI * k / N), sd)) for k in range(N)]; rs = ((1.0, .0), (.985, .035), (.95, .055), (0.0, .06)); vs = [(a * q * (R0[k] if q else 1) * C(2 * PI * k / N), b * q * (R0[k] if q else 1) * SN(2 * PI * k / N), z) for q, z in rs for k in range(N)]; fs = [(j * N + k, j * N + (k + 1) % N, (j + 1) * N + (k + 1) % N, (j + 1) * N + k) for j in range(3) for k in range(N)]; me = bpy.data.meshes.new("pud"); me.from_pydata(vs, [], fs); me.polygons.foreach_set("use_smooth", [True] * len(fs)); me.materials.append(GW_); put(me, (G + x, y, 0))
    [puddle(*a) for a in ((-3, -3.2, 3.6, 2.3, 1), (4.5, -6.5, 3.2, 2.0, 2), (-7, -8.5, 2.6, 1.9, 3), (1, .2, 4.8, 1.3, 4), (7.6, -1.2, 2.0, 2.6, 5), (-2, -10.3, 3.2, 1.3, 6))]
    VW.wm(lambda t: [setattr(o, "scale", (1, 1, .78 + .26 * math.sin(t * w + p))) for o, p, w in D])
# ---------------------------------------------------------------- the soda fridge (a prop: it faces +y, the camera can stand where it is) and the eyes in the bottles
def eyeball(r):  # looks along +z: white, iris, pupil as rings of one ball, a wet coat
    A = [0, 9, 15, 21, 27, 31, 34, 50, 70, 90, 115, 140, 165, 180]; me = bpy.data.meshes.get("beye")
    if not me:
        me = turned("beye", [(SN(rad(a)), C(rad(a)) * (1 if a > 31 else 1.03)) for a in A], sol("eyw", "#eadfc8", .05, var=.06), 28)
        for c, n in (("#060606", "eyp"), ("#a8c22c", "eyi"), ("#3a4410", "eyo")): me.materials.append(sol(n, c, .04, var=.1))
        for p in me.polygons: a = A[p.index // 28 + 1]; p.material_index = 1 if a <= 15 else 2 if a <= 27 else 3 if a <= 31 else 0
        for m in me.materials: m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1; m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .12 if "eyi" in m.name else .0; m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.5, .7, .1, 1)
    return put(me, (0, 0, 0), 0, r)
def build_fridge(n, melt):
    F.CUR[0] = n; P = E(n, (0, 0, -80)); st = sol("chrome", "#b9c0c8", .22, metal=.85, var=.03) if not melt else wet(sol("mst", "#6a7468", .2, metal=.6)); red = sol("fred", "#d8281c", .3, var=.03); ins = sol("fins", "#f2f6fa", .5, var=.02) if not melt else sol("fin2", "#1a2420", .3); W, H, D = 13.2, 9.0, 2.2; B = bottles(); gl = sold_new.glass("n_glass"); r = random.Random(3)
    # (built facing -y like every picture, then the whole thing is turned round)
    box((0, D / 2 + .05, H / 2), (W, .1, H), ins, bevel=.02, parent=P); [box((x, D / 2, H / 2), (.16, D, H), st, bevel=.03, parent=P) for x in (-6.6, -2.2, 2.2, 6.6)]; box((0, D / 2, .35), (W + .3, D, .7), st, bevel=.06, parent=P); box((0, D / 2, H + .55), (W + .3, D + .2, 1.5), red if not melt else wet(red), bevel=.1, parent=P)
    im = Image.new("RGB", (1800, 190), "#e5281c"); d = ImageDraw.Draw(im); d.rectangle((0, 8, 1800, 20), fill="#fff4d8"); d.rectangle((0, 170, 1800, 182), fill="#fff4d8"); d.text((900, 95), "ICE COLD GLUG", font=ft("TitanOne", 120), anchor="mm", fill="#fffaf0"); picture(n + "_hd", im, 12.4, 1.3, P, (0, -.13, H + .55), .6 if not melt else .25)
    X[n + "_eyes"] = []
    for k, z in enumerate((.8, 2.75, 4.7, 6.65)):
        box((0, D / 2, z - .05), (W - .2, D - .3, .07), st, bevel=.01, parent=P)
        for j in range(18):
            x = -6.12 + .72 * j
            if min(abs(x - q) for q in (-2.2, 2.2)) < .34: continue
            for y in (.45, 1.25)[:1 if melt else 2]:
                i = (j // 3 + k) % 4; L = bottle(B, i, (x, y, z), P, 1.05, 0)
                if melt:  # no paper, clear glass, dark soda, and something looks out of it
                    for o in L[1:2]: bpy.data.objects.remove(o)
                    L[0].data = L[0].data.copy(); L[0].data.materials[0] = gl; lq = bpy.data.materials.get("b_liq") or RS.glow("b_liq", "#3a1206", .5); q = put(turned("liq", [(0, .03), (.24, .03), (.27, .08), (.25, .3), (.25, .9), (0, .92)], lq, 20), (x, y, z), 0, 1.05, P)
                    if r.random() < .62: e = eyeball(.235); e.parent = P; e.location = (x, y - .12, z + .50 * 1.05); X[n + "_eyes"].append((e, r.uniform(0, 9)))
    for x in (-4.4, 0, 4.4):
        [box((x + q * 2.02, -.06, H / 2 + .35), (.18, .14, H - .7), st, bevel=.03, parent=P) for q in (-1, 1)]; [box((x, -.06, z), (4.2, .14, .2), st, bevel=.03, parent=P) for z in (.8, H - .1)]; cyl((x + 1.75, -.24, 3.4), (x + 1.75, -.24, 5.6), .07, .07, st, 12, P)
        g = box((x, -.04, H / 2 + .35), (3.9, .03, H - 1.1), gl, bevel=0, parent=P); g.visible_shadow = False
    for x in (-4.4, 0, 4.4): q = light("AREA", (x, .2, H - .3), 60 if not melt else 26, "#eaf6ff" if not melt else "#ff7a4a", 2.5, (x, 1.0, 0)); q.parent = P
    if melt:  # the writing: a finger in the wet glass, running down
        W2, H2 = 1300, 1500; a = Image.new("L", (W2, H2), 0); d = ImageDraw.Draw(a); r = random.Random(8); y = 150
        for s_ in ("DON'T", "LET THEM", "KNOW YOU", "CAN SEE"):
            f = fit("PermanentMarker", s_, 1120, 250); b = d.textbbox((W2 / 2, y + 130), s_, font=f, anchor="mm"); d.text((W2 / 2 + r.uniform(-14, 14), y + 130), s_, font=f, anchor="mm", fill=255)
            for _ in range(9):
                x = r.uniform(b[0] + 20, b[2] - 20); y0 = y + 170
                if a.getpixel((int(x), int(y0))) > 100: l = r.uniform(60, 240); d.line((x, y0, x, y0 + l), fill=235, width=9); d.ellipse((x - 9, y0 + l - 8, x + 9, y0 + l + 14), fill=255)
            y += 325
        a = a.filter(ImageFilter.GaussianBlur(1.6)); im = Image.new("RGBA", (W2, H2), (226, 255, 236, 0)); im.putalpha(a); f = os.path.join(GW.cast.TEX if hasattr(GW.cast, "TEX") else os.environ.get("CAST_TEX", "/tmp"), "b_write.png"); im.save(f)
        m = bpy.data.materials.new("b_write"); m.use_nodes = True; t = m.node_tree; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f); b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.7, .95, .8, 1); b.inputs["Emission Color"].default_value = (.62, 1, .78, 1); b.inputs["Emission Strength"].default_value = .85; t.links.new(i.outputs["Alpha"], b.inputs["Alpha"]); m.surface_render_method = "BLENDED"
        me = bpy.data.meshes.new("b_write"); me.from_pydata([(-1.95, -.10, 2.9), (1.95, -.10, 2.9), (1.95, -.10, 7.4), (-1.95, -.10, 7.4)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[k], "uv", q) for k, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = put(me, (0, 0, 0), 0, 1, P); o.visible_shadow = False
        for k in range(26): x = r.uniform(-6.4, 6.4); drip(x, -.16, H - .05 - r.uniform(0, .2), r.uniform(.3, 1.6), r.uniform(.05, .10), P)
    P.rotation_euler = (0, 0, PI); F.CUR[0] = None; return P
def fridge(n, G, look=None):  # put it in the store; look: a world point the eyes follow
    P = VW.use(n); P.location = (G, FY - .4, 0)
    for e, p in X.get(n + "_eyes", ()):
        a = X.get("abs", 0); s = math.floor(a * .8 + p); k = .35 if look else 1; e.rotation_euler = (rad(90 + 18 * k * noise.noise((s * 1.7, p, 1)) * 2), 0, rad(55 * k * noise.noise((s * 1.7, p, 7)) * 1.6))
_bp0 = VW.build_props
def build_props():
    _bp0(); build_fridge("bfridge", False); build_fridge("mfridge", True); F.CUR[0] = "mon"; f = os.environ.get("MON")
    if f: import blind_monster as BMN; X["mon"] = BMN.Monster(f); [setattr(o, "location", (0, 0, -80)) for o in X["mon"].objs[:1]]
    F.CUR[0] = None
VW.build_props = build_props
def lamps(n, k):  # how bright the lamps of a store are right now (1 = on, 0 = off)
    for o in X[n + "_tubes"]: o["e0"] = o.get("e0", o.data.energy); o.data.energy = o["e0"] * k
    b = X[n + "_tm"].node_tree.nodes["Principled BSDF"]; b["e0"] = b.get("e0", b.inputs["Emission Strength"].default_value); b.inputs["Emission Strength"].default_value = b["e0"] * max(k, .02)
VW.SETS["bstore"] = lambda: build_store(BX, "bstore", False); VW.SETS["bmelt"] = lambda: build_store(BM, "bmelt", True)
VW.MOOD["bwarm"] = dict(hor="#ffe9c8", top="#ffe9c8", amb=.85, sun=("#ffe6c0", .0, (.2, .5, -.8)), fog=("#f2dcb0", 60, 260, .2), key=("#fff2e0", 2.3), rim=("#ffe2b8", 2.4)); VW.SETMOOD["bstore"] = "bwarm"
VW.MOOD["bdark"] = dict(hor="#0c2c28", top="#08201e", amb=.16, sun=("#bfe8cf", .0, (.2, .5, -.8)), fog=("#0e3a34", 12, 44, .62), key=("#d2ffe6", 1.15), rim=("#ff5a34", 2.6)); VW.SETMOOD["bmelt"] = "bdark"
