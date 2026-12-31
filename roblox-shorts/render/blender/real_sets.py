"""Rich, real-looking sets for the block kids: painted materials with grain, grout, wear and polish, carved trim, warm lamps. The kids stay simple, the places do not."""
import math, random, os, sys
import bpy, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from mathutils import Vector as V
import film as F, cast, villain_world as VW
from film import box, cyl, mesh, light, text
TD = os.environ.get("CAST_TEX") or "/tmp/real_sets"; os.makedirs(TD, exist_ok=True); FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
_N = {}
def noise_(n, cell, seed=0, oct=4):  # soft seamless noise, 0..1
    k = (n, cell, seed, oct)
    if k in _N: return _N[k]
    r = np.random.default_rng(seed); cx, cy = cell if hasattr(cell, "__len__") else (cell, cell); out = np.zeros((n, n), np.float32); amp = 1; tot = 0
    for o in range(oct):
        gx, gy = min(n, cx * 2 ** o), min(n, cy * 2 ** o); g = r.random((gy, gx)).astype(np.float32); g = np.pad(g, ((1, 1), (1, 1)), "wrap"); px, py = n // gx, n // gy; im = Image.fromarray(g).resize(((gx + 2) * px, (gy + 2) * py), Image.BICUBIC); a = np.asarray(im)[py:py + gy * py, px:px + gx * px]; a = np.asarray(Image.fromarray(a).resize((n, n))); out += a * amp; tot += amp; amp *= .5
    out /= tot; lo, hi = out.min(), out.max(); _N[k] = (out - lo) / (hi - lo); return _N[k]
hx = lambda c: np.array(cast.rgb(c)[:3], np.float32)
def save(n, a):
    f = os.path.join(TD, f"rs_{n}.png")
    if not os.path.exists(f): t = f + f".{os.getpid()}.png"; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(t); os.replace(t, f)
    return f
def mat(name, col, size, bump=None, rough=(.5, .5), bstr=.3, spec=.4, metal=0.0, emit=0.0):
    """col / bump: picture files laid over the object by its own axes, one repeat every `size` metres; rough: (dark, light) roughness, read from the bump picture"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; N, L = t.nodes.new, t.links.new; g = N("ShaderNodeNewGeometry"); mp = N("ShaderNodeMapping"); sz = size if hasattr(size, "__len__") else (size,) * 3; mp.inputs["Scale"].default_value = tuple(1 / q for q in sz); L(g.outputs["Position"], mp.inputs[0])
    def tex(f, data=False): i = N("ShaderNodeTexImage"); i.image = bpy.data.images.load(f, check_existing=True); i.projection = "BOX"; i.projection_blend = .02; i.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; L(mp.outputs[0], i.inputs[0]); return i.outputs[0]
    c = tex(col); ao = N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 1.6; r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .1; e[1].position = .8; e[0].color = (.42, .34, .28, 1); L(ao.outputs["AO"], r.inputs[0]); x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; L(c, x.inputs[6]); L(r.outputs[0], x.inputs[7]); L(x.outputs[2], b.inputs["Base Color"])
    b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough[1]
    if bump: h = tex(bump, True); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = bstr; bp.inputs["Distance"].default_value = .05; L(h, bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); q = N("ShaderNodeMapRange"); q.inputs[3].default_value = rough[1]; q.inputs[4].default_value = rough[0]; L(h, q.inputs[0]); L(q.outputs[0], b.inputs["Roughness"])
    return m
def solid(name, c, rough=.4, metal=0.0, var=.12, seed=3, size=2.0, spec=.45): n = noise_(512, 6, seed)[..., None]; return mat(name, save(name, hx(c) * (1 - var + 2 * var * n)), size, rough=(rough, rough), spec=spec, metal=metal)
def glow(name, c, e): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = cast.lin(c); b.inputs["Emission Strength"].default_value = e; return m
def wood(name, dark, light, n=1024, planks=0, across=False, seed=5, gloss=.32):  # long grain, darker veins, a little figure; planks: that many boards per repeat
    g = noise_(n, (32, 2), seed, 4); w = noise_(n, (4, 2), seed + 1, 3); y = np.arange(n) / n; X_ = np.tile(y[None], (n, 1)); ring = .5 + .5 * np.sin((X_ * 9 + w * 2.6) * 2 * np.pi); a = .55 * g + .30 * ring + .15 * w; bump = np.ones((n, n), np.float32) * 210 + g * 40
    if planks:
        k = (X_ * planks).astype(int); r = np.random.default_rng(seed); a = a * .75 + r.random(planks)[np.clip(k, 0, planks - 1)] * .3; e = np.minimum((X_ * planks) % 1, 1 - (X_ * planks) % 1); gap = np.clip(e / .02, 0, 1); a *= .35 + .65 * gap; bump *= .2 + .8 * gap
    c = hx(dark) + (hx(light) - hx(dark)) * np.clip(a, 0, 1)[..., None]
    if across: c, bump = c.transpose(1, 0, 2), bump.T
    return save(name, c), save(name + "_b", bump)
def floor_tex(n=2048):  # polished school floor: cream stone tiles with speckles, a sun medallion of teal, brick red and brass in every other tile
    S = n; im = Image.new("RGB", (S, S), (226, 208, 172)); d = ImageDraw.Draw(im); h = S // 2; teal, red, br, dk = (28, 92, 96), (150, 48, 36), (206, 154, 62), (34, 44, 58)
    for i in range(2):
        for j in range(2):
            x, y = i * h, j * h; cx, cy = x + h / 2, y + h / 2
            if (i + j) % 2: d.rectangle((x, y, x + h, y + h), fill=teal); d.rectangle((x + 26, y + 26, x + h - 26, y + h - 26), outline=br, width=9)
            pet = lambda k, r0, r1, w, c, off=0: [d.polygon([(cx + r * math.cos(t + q), cy + r * math.sin(t + q)) for r, q in ((r0, 0), ((r0 + r1) * .55, w), (r1, 0), ((r0 + r1) * .55, -w))], fill=c) for t in [2 * math.pi * (m + off) / k for m in range(k)]]
            if (i + j) % 2: pet(16, 60, h * .40, .10, br); pet(8, 40, h * .33, .19, (232, 214, 176)); pet(8, 40, h * .27, .15, red, .5); d.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), fill=br); d.ellipse((cx - 40, cy - 40, cx + 40, cy + 40), fill=dk)
            else:
                [d.polygon([(px, py), (px + sx * 210, py), (px, py + sy * 210)], fill=red) for px, py, sx, sy in ((x, y, 1, 1), (x + h, y, -1, 1), (x, y + h, 1, -1), (x + h, y + h, -1, -1))]; d.polygon([(cx, cy - 190), (cx + 190, cy), (cx, cy + 190), (cx - 190, cy)], outline=br, width=12); pet(8, 14, 130, .22, teal)
    r = random.Random(4)
    for _ in range(9000): x, y, q = r.random() * S, r.random() * S, r.uniform(1, 4.5); c = im.getpixel((int(x), int(y))); k = r.choice((.72, .85, 1.12, 1.2)); d.ellipse((x - q, y - q * .8, x + q, y + q * .8), fill=tuple(int(min(255, v * k)) for v in c))
    b = Image.new("L", (S, S), 235); e = ImageDraw.Draw(b)
    for q in (0, h, S): [z.line(l, fill=f, width=7) for z, f in ((d, (92, 78, 62)), (e, 40)) for l in ((q, 0, q, S), (0, q, S, q))]
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32) * (.86 + .22 * noise_(S, 5, 9))[..., None]; bb = np.asarray(b.filter(ImageFilter.GaussianBlur(1.5)), np.float32) - 50 * noise_(S, 8, 12) ** 2; return save("floor", a), save("floor_b", bb)
def tile_tex(name, c, n=1024, k=4):  # glazed wall tiles, every one a slightly different shade
    a = np.zeros((n, n, 3), np.float32); b = np.zeros((n, n), np.float32); r = np.random.default_rng(8); y, x = np.mgrid[0:n, 0:n] / n; row = (y * k * 2).astype(int); u = (x * k + (row % 2) * .5) % k; col = u.astype(int); sh = r.random((k * 2, k)); fu, fv = u % 1, (y * k * 2) % 1; e = np.minimum(np.minimum(fu, 1 - fu) * 2, np.minimum(fv, 1 - fv)); g = np.clip((e - .035) / .05, 0, 1); a = hx(c) * (.78 + .34 * sh[row, col] + .16 * noise_(n, 8, 2))[..., None]; a = a * g[..., None] + np.array([176, 164, 140]) * (1 - g[..., None]); return save(name, a), save(name + "_b", 40 + 200 * np.clip((e - .03) / .11, 0, 1))
def plaster(name, c, c2, n=1024):  # painted wallpaper: a quiet leaf-and-star print over soft plaster
    im = Image.new("RGB", (n, n), tuple(int(v) for v in hx(c))); d = ImageDraw.Draw(im); q = tuple(int(v) for v in hx(c2))
    for cx, cy in ((n / 4, n / 4), (3 * n / 4, 3 * n / 4)):
        for k in range(8): t = k * math.pi / 4; L = 92 if k % 2 == 0 else 58; d.polygon([(cx + r * math.cos(t + o), cy + r * math.sin(t + o)) for r, o in ((10, 0), (L * .55, .22), (L, 0), (L * .55, -.22))], fill=q)
    for i in range(-2, 4): d.line((i * n / 2, 0, i * n / 2 + n, n), fill=q, width=5); d.line((i * n / 2, n, i * n / 2 + n, 0), fill=q, width=5)
    return save(name, np.asarray(im.filter(ImageFilter.GaussianBlur(1)), np.float32) * (.95 + .08 * noise_(n, 6, 21))[..., None])
def steel(name, c, n=512):  # painted metal: brushed, slightly uneven, a few rubbed spots
    g = noise_(n, (2, 64), 31, 3); w = noise_(n, 5, 33); a = hx(c) * (.84 + .16 * g + .18 * w)[..., None]; return save(name, a), save(name + "_b", 150 + 60 * g + 40 * w)
HX = 1400
def lockers(x, y0, n, side, MT):  # a run of n lockers along +y against the wall at x; side = +1 faces +x
    w, h, d = 1.55, 6.9, 1.1; cx = x + side * d / 2; fx = x + side * (d + .02)
    box((cx, y0 + n * w / 2, .18), (d - .1, n * w, .36), MT["dark"], bevel=.02); box((cx + side * .06, y0 + n * w / 2, h + .48), (d + .22, n * w + .1, .22), MT["wood"], bevel=.05)
    for i in range(n):
        y = y0 + (i + .5) * w; m = MT["loc"][(i * 7 + int(y0)) % 5 // 4]; box((cx, y, h / 2 + .36), (d, w - .03, h), m, bevel=.03); box((fx, y, h / 2 + .36), (.09, w - .16, h - .22), m, bevel=.045)
        for z in (6.55, 6.35, 6.15, 1.45, 1.25, 1.05): box((fx + side * .05, y, z), (.05, .80, .075), MT["dark"], bevel=.015)
        box((fx + side * .10, y + .48, 3.9), (.12, .15, .85), MT["chrome"], bevel=.04); cyl((fx + side * .04, y + .48, 4.75), (fx + side * .15, y + .48, 4.75), .13, .11, MT["chrome"], 18); box((fx + side * .06, y - .1, 5.55), (.03, .46, .26), MT["brass"], bevel=.03)
def door(x, y, side, MT, label=None):
    fx = x + side * .1; box((fx, y, 3.7), (.34, 3.5, 7.4), MT["door"], bevel=.03); [box((x + side * .2, y + s * 2.0, 3.95), (.6, .5, 7.9), MT["trim"], bevel=.08) for s in (-1, 1)]; box((x + side * .24, y, 8.0), (.72, 4.7, .55), MT["trim"], bevel=.09); box((x + side * .30, y, 8.36), (.9, 5.0, .2), MT["trim"], bevel=.06)
    f = fx + side * .19; box((f, y, 5.5), (.05, 1.9, 2.5), MT["pane"], bevel=.02); [box((f + side * .02, y + s * 1.0, 5.5), (.16, .16, 2.8), MT["door"], bevel=.04) for s in (-1, 1)]; [box((f + side * .02, y, z), (.16, 2.1, .16), MT["door"], bevel=.04) for z in (4.15, 5.5, 6.85)]; box((f + side * .02, y, 5.5), (.12, .1, 2.6), MT["door"], bevel=.02)
    for z, hh in ((2.35, 2.2),): box((f, y, z), (.08, 2.5, hh), MT["door"], bevel=.06); box((f + side * .05, y, z), (.08, 2.0, hh - .5), MT["door"], bevel=.07)
    box((f + side * .02, y + 1.42, 3.7), (.05, .24, .9), MT["brass"], bevel=.03); cyl((f, y + 1.42, 3.75), (f + side * .28, y + 1.42, 3.75), .05, .05, MT["brass"], 12); o = F.prim("uv", 20, 12); o.scale = (.15,) * 3; o.location = (f + side * .32, y + 1.42, 3.75); F.link(o); o.data.materials.append(MT["brass"]); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    if label: box((f + side * .02, y, 7.35), (.06, 1.5, .5), MT["brass"], bevel=.04); text(label, (f + side * .07, y, 7.35), .34, MT["ink"], (90, 0, 90 * side), .01)
def globe(x, y, z, MT, e=230):  # a brass rod, a collar and a glowing glass ball
    cyl((x, y, z), (x, y, 12.0), .05, .05, MT["brass"], 10); cyl((x, y, 11.45), (x, y, 11.6), .14, .36, MT["brass"], 24); cyl((x, y, z - .10), (x, y, z + .10), .46, .22, MT["brass"], 32); cyl((x, y, z - .2), (x, y, z - .1), .50, .50, MT["brass"], 28); o = F.prim("uv", 32, 18); o.scale = (.62, .62, .58); o.location = (x, y, z - .58); F.link(o); o.data.materials.append(MT["bulb"]); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.visible_shadow = False
    light("POINT", (x, y, z - .7), e, "#ffe6c2", .7)
def paper(x, y, z, side, w, h, c, seed):  # a kid's drawing / note, painted
    r = random.Random(seed); im = Image.new("RGB", (256, int(256 * h / w)), c); d = ImageDraw.Draw(im); H = im.size[1]; k = seed % 4; pal = ["#c8392b", "#2a6fb0", "#e2a21f", "#3b8a4a", "#7a4aa0"]
    if k == 0: d.ellipse((50, 30, 206, 186), outline=pal[seed % 5], width=14); d.ellipse((95, 80, 113, 98), fill="#222"); d.ellipse((143, 80, 161, 98), fill="#222"); d.arc((90, 90, 166, 156), 10, 170, fill="#222", width=9)
    elif k == 1: d.rectangle((60, H * .5, 196, H * .85), fill=pal[seed % 5]); d.polygon([(40, H * .5), (128, H * .18), (216, H * .5)], fill=pal[(seed + 2) % 5])
    elif k == 2: [d.line((28, 40 + q * 24, 228 - r.randint(0, 80), 40 + q * 24), fill="#555", width=6) for q in range(int((H - 60) / 24))]
    else: [d.polygon([(128 + 90 * math.cos(t), H / 2 + 90 * math.sin(t)), (128 + 34 * math.cos(t + .4), H / 2 + 34 * math.sin(t + .4)), (128 + 34 * math.cos(t - .4), H / 2 + 34 * math.sin(t - .4))], fill=pal[seed % 5]) for t in [q * 2 * math.pi / 7 for q in range(7)]]; d.ellipse((92, H / 2 - 36, 164, H / 2 + 36), fill="#f0c040")
    f = save(f"pap{seed}", np.asarray(im, np.float32)); m = bpy.data.materials.new(f"pap{seed}"); m.use_nodes = True; t = m.node_tree; i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f); b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .9; t.links.new(i.outputs[0], b.inputs["Base Color"]); a = math.radians(r.uniform(-7, 7)); q = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; me = [(x, y + side * (u * math.cos(a) - v * math.sin(a)), z + u * math.sin(a) + v * math.cos(a)) for u, v in q]; o = mesh(me, [(0, 1, 2, 3)], m); uv = o.data.uv_layers.new(); [setattr(uv.data[k], "uv", p) for k, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
def build_hallway():
    F.CUR[0] = "shall"; random.seed(3); W = 7.6; Y0, Y1 = -26, 62; X = HX; wd, wb = wood("wd", "#4a2412", "#a35e2c"); dd, db = wood("dr", "#5c2c14", "#b06a34", seed=9); fd, fb = floor_tex(); td, tb = tile_tex("tl", "#2f7f74"); s1, s2 = steel("st1", "#2c5f9e"), steel("st2", "#c9922e")
    MT = dict(floor=mat("floor", fd, 5.0, fb, (.10, .55), .25, .5), wood=mat("wood", wd, 3.2, wb, (.24, .40), .2), door=mat("door", dd, (3.2, 3.2, 6.4), db, (.24, .40), .2), tile=mat("tile", td, 2.6, tb, (.12, .7), .5, .5), wall=mat("wall", plaster("pl2", "#efe2bd", "#d9c796"), 3.4, rough=(.8, .8), spec=.2), trim=solid("trim", "#f1e6cc", .38, var=.05), ceil=solid("ceil2", "#f4ecd8", .75, var=.03, size=5), dark=solid("dark", "#1a2433", .5), chrome=solid("chrome", "#c4c8ce", .22, 1.0, .05), brass=solid("brass", "#d49a3e", .26, 1.0, .10), pane=solid("pane", "#5d7f8c", .08, var=.18, size=4, spec=.8), ink=solid("ink", "#2a1a10", .6), cork=solid("cork", "#a8713c", .9, var=.22, size=.8), bulb=glow("bulb", "#ffd9a0", 1.7), red=solid("red", "#b8261c", .25), loc=[mat("loc1", s1[0], 2, s1[1], (.24, .42), .12), mat("loc2", s2[0], 2, s2[1], (.24, .42), .12)])
    L = Y1 - Y0; cy = (Y0 + Y1) / 2; box((X, cy, -.1), (2 * W, L, .2), MT["floor"], bevel=0)
    for s in (-1, 1):
        x = X + s * W; box((x + s * .3, cy, 6), (.6, L, 12), MT["wall"], bevel=0); box((x - s * .05, cy, 2.0), (.10, L, 4.0), MT["tile"], bevel=0); box((x - s * .10, cy, .32), (.2, L, .64), MT["wood"], bevel=.05); box((x - s * .12, cy, 4.1), (.26, L, .30), MT["wood"], bevel=.07); box((x - s * .08, cy, 4.36), (.16, L, .12), MT["wood"], bevel=.03)
        for k, (z, d) in enumerate(((11.0, .22), (11.3, .42), (11.62, .72))): box((x - s * d / 2, cy, z), (d, L, .34), MT["trim"], bevel=.09)
    box((X, cy, 12.3), (2 * W, L, .3), MT["ceil"], bevel=0); [box((X + sx * 2.6, cy, 11.95), (.42, L, .5), MT["trim"], bevel=.08) for sx in (-1, 1)]
    y = Y0 + 1
    while y < Y1: box((X, y, 11.9), (2 * W, .55, .62), MT["trim"], bevel=.09); box((X, y, 11.55), (2 * W, .30, .14), MT["trim"], bevel=.04); y += 5.0
    for i, y in enumerate(range(-21, 60, 10)): globe(X, y + .5, 9.9, MT, 500)
    # left: lockers, a door, lockers ...; right: a door, the notice board, lockers ...
    for y in range(-24, 58, 20): lockers(X - W + .06, y, 7, 1, MT); door(X - W, y + 15.4, 1, MT, f"{101 + (y + 24) // 10}")
    for y in range(-14, 58, 20): lockers(X + W - .06, y + 1, 7, -1, MT); door(X + W, y - 3.4, -1, MT, f"{102 + (y + 14) // 10}")
    for j, y in enumerate((-20.5, 19.0)): pass
    for j, (sx, y) in enumerate(((-1, -9.9 + 4.0), (1, 7.0 + 3.2))): pass
    # high up over the lockers: framed class pictures, pennants, a clock
    for y in range(-22, 58, 5):
        for s in (-1, 1):
            if (y + s) % 3 == 0: continue
            x = X + s * (W - .06); box((x, y, 9.6), (.14, 2.0, 1.5), MT["wood"], bevel=.05); [paper(x - s * .08, y, 9.6, -s, 1.6, 1.1, ("#f2ead6", "#e6eef2", "#f6e2c8")[y % 3], (y + 40) * 2 + (s > 0))]
    # the far end: a big arched window with daylight, double doors under it
    box((X, Y1 + .3, 6), (2 * W, .6, 12), MT["wall"], bevel=0); sky = glow("sky", "#a8d8f0", 1.05); box((X, Y1 - .1, 7.4), (6.0, .1, 5.6), sky, bevel=0); [box((X + q, Y1 - .2, 7.4), (.2, .2, 5.8), MT["trim"], bevel=.04) for q in (-3, -1, 1, 3)]; [box((X, Y1 - .2, z), (6.2, .2, .2), MT["trim"], bevel=.04) for z in (4.6, 7.4, 10.2)]; light("AREA", (X, Y1 - 1, 7.4), 450, "#cfe8f6", 6, (X, 0, 2))
    box((X, Y0 - .3, 6), (2 * W, .6, 12), MT["wall"], bevel=0)
    # small things: an extinguisher, a bin, a plant
    cyl((X + W - .5, -20.6, 3.4), (X + W - .5, -20.6, 5.0), .27, .27, MT["red"], 20); cyl((X + W - .5, -20.6, 5.0), (X + W - .5, -20.6, 5.25), .14, .10, MT["dark"], 14)
    # the sandwich that cost the Earth: toast, cheese that hangs over the edge, ham, lettuce
    P = F.empty("sand", (X, 0, -40)); F.link(P); VW.X["sand"] = P; cr, inn, ch, ham, gr = solid("crust", "#a8662a", .8, size=.6), solid("bread", "#f0d49a", .9, size=.5), solid("cheese", "#ffb51c", .35), solid("ham", "#e08a7e", .5, size=.4), solid("leaf", "#5fa83a", .5, size=.4)
    for z in (0, .52): box((0, 0, z), (1.5, 1.3, .20), cr, bevel=.09, parent=P); box((0, 0, z), (1.38, 1.18, .215), inn, bevel=.05, parent=P)
    blob_ = F.blob((0, 0, .15), (.84, .74, .09), gr, 3, P, .35, 3); box((0, 0, .24), (1.42, 1.22, .10), ham, rot=4, bevel=.04, parent=P); box((0, 0, .34), (1.5, 1.32, .09), ch, rot=0, bevel=.03, parent=P)
    for x_, y_, h_ in ((-.45, -.66, .34), (.15, -.67, .48), (.55, -.66, .26)): box((x_, y_, .34 - h_ / 2), (.24, .05, h_), ch, bevel=.02, parent=P)
    F.CUR[0] = None
VW.SETS["shall"] = build_hallway
VW.MOOD["hallwarm"] = dict(hor="#ffe6bc", top="#ffe6bc", amb=.80, sun=("#ffdca0", .0, (.2, .5, -.8)), fog=("#f2d9a2", 60, 260, .25), key=("#fff2e0", 2.3), rim=("#ffdca8", 2.4)); VW.SETMOOD["shall"] = "hallwarm"
def shine():  # reflections in the polished floor
    e = F.sc.eevee; e.use_raytracing = True; e.ray_tracing_method = "SCREEN"; e.ray_tracing_options.resolution_scale = "2"; e.ray_tracing_options.trace_max_roughness = .45
