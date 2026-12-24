"""Natural messy hair: a few hundred thin wavy locks with painted strands and frayed tips, laid over the head from a crown whorl.
build(obj, mat, HC, sup, style, cols) -> object. cols = (root, mid, tip) linear RGB vectors. Our standard hair for every character."""
import math, random, os, tempfile
import numpy as np
from mathutils import Vector as V
from PIL import Image, ImageFilter
# drop(az) = how low a lock ends, in head heights from the centre (+up); az 0 = face, 90 = character's left
def _k(pts):  # smooth curve through (|az|, z)
    return lambda a: float(np.interp(abs((a + 180) % 360 - 180), [p[0] for p in pts], [p[1] for p in pts]))
STYLE = {
 "messy":  dict(drop=_k([(0, .04), (25, .12), (50, -.12), (80, -.62), (130, -.8), (180, -.86)]), part=-16, sweep=16, wave=9, curl=.13, vol=.24, w=.105, jag=.26, n=1.15, fly=70, tuft=230, dome=.24),
 "short":  dict(drop=_k([(0, .36), (30, .3), (55, .12), (80, -.12), (130, -.45), (180, -.62)]), part=-34, sweep=30, wave=7, curl=.08, vol=.18, w=.1, jag=.14, n=1.1, fly=50, tuft=170, dome=.2),
 "choppy": dict(drop=_k([(0, .06), (30, .0), (55, -.3), (80, -.72), (130, -.86), (180, -.92)]), part=10, sweep=-14, wave=6, curl=.07, vol=.21, w=.105, jag=.28, n=1.15, fly=60, tuft=200, dome=.23),
 "long":   dict(drop=_k([(0, .16), (28, .12), (38, .0), (43, -1.75), (56, -1.7), (64, -.95), (112, -.95), (126, -2.0), (180, -2.15)]), part=-8, sweep=10, wave=7, curl=.09, vol=.2, w=.115, jag=.1, n=1.3, fly=60, tuft=110, dome=.2),
 "curly":  dict(drop=_k([(0, .2), (30, .14), (55, -.1), (80, -.5), (130, -.72), (180, -.76)]), part=0, sweep=8, wave=26, curl=.2, vol=.34, w=.12, jag=.14, n=1.1, fly=80, tuft=300, dome=.26)}
_T = None
def strands():  # greyscale strands + a frayed, see-through tip
    global _T
    if _T: return _T
    r = np.random.default_rng(3); W, H = 256, 1024; x = np.zeros(W)
    for f, a in ((9, .16), (23, .22), (55, .24), (110, .2)): x += a * np.interp(np.linspace(0, f, W), np.arange(f + 2), r.uniform(-1, 1, f + 2))
    shade = np.clip(.78 + x[None, :] + .05 * np.sin(np.linspace(0, 9, H))[:, None], .3, 1.25); u = np.linspace(-1, 1, W)
    ends = np.interp(np.linspace(0, 34, W), np.arange(36), r.uniform(.52, 1, 36)) - .5 * np.abs(u) ** 2.2; v = np.linspace(0, 1, H)[:, None]
    edge = 1 - np.clip((np.abs(u) - (.86 + .1 * np.interp(np.linspace(0, 30, H), np.arange(32), r.uniform(-1, 1, 32))[:, None])) / .06, 0, 1); a = np.clip((ends[None, :] - v) / .035, 0, 1) * edge
    f = os.path.join(tempfile.mkdtemp(), "strands.png"); Image.fromarray((np.dstack([np.clip(shade / 1.25, 0, 1)] * 3 + [a]) * 255).astype("uint8"), "RGBA").save(f); _T = f; return f
def material(bpy, name, rough=.72):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .18
    i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(strands()); i.extension = "EXTEND"; c = t.nodes.new("ShaderNodeVertexColor"); c.layer_name = "Col"; x = t.nodes.new("ShaderNodeVectorMath"); x.operation = "MULTIPLY"
    t.links.new(i.outputs[0], x.inputs[0]); t.links.new(c.outputs[0], x.inputs[1]); t.links.new(x.outputs[0], b.inputs["Base Color"]); t.links.new(i.outputs[1], b.inputs["Alpha"]); t.links.new(x.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .16; return m
def build(bpy, sc, HC, sup, HH, style, cols, seed=1):
    S = STYLE[style]; R = random.Random(seed); vs, fs, uv, col = [], [], [], []; root, mid, tip = cols; crown = V((.04, .16, 1))
    def surf(az, z, off):  # a point on the head at height z (head heights), pushed out by off; below the jaw it hangs straight
        el = math.asin(max(-1, min(1, math.copysign(abs(max(z, -.55)) ** (1 / .42), z)))); th = math.radians(az); g = lambda v: math.copysign(abs(v) ** (1 / .72), v); p = HC + sup(math.atan2(g(math.sin(th)), g(math.cos(th))), el); q = p - HC; q.z = 0; n = (V((q.x, q.y, 0)).normalized() * math.cos(el) + V((0, 0, 1)) * math.sin(el)).normalized() if q.length > 1e-4 else V((0, 0, 1))
        lump = .72 + .34 * math.sin(math.radians(az) * 5 + 1.3 + z * 3) * math.sin(z * 6.5 + az * .05) + .2 * math.sin(math.radians(az) * 11 + z * 9); rr = min(1, V((q.x, q.y, 0)).length / .62)
        p = p + n * (off * lump) + V((0, 0, S['dome'] * (1 - rr ** 2.4))); p.z = HC.z + z * HH + n.z * off if z < -.55 else p.z; return p, n
    def lock(az, z0, z1, w, lift, wv, ph, tint, flick, N=15, base=0):
        pts = []; side = ((az - S["part"] + 180) % 360) - 180
        for i in range(N + 1):
            t = i / N; z = z0 + (z1 - z0) * t ** 1.12; a = az + S["sweep"] * t * (1 if abs(side) < 70 else .3) + wv * math.sin(ph + t * (4.2 + S["curl"] * 22)) * t
            off = lift * (.35 + .65 * math.sin(min(1, t * 1.25) * math.pi * .62)) + S["curl"] * .5 * math.sin(ph * 1.7 + t * (5 + S["curl"] * 26)) * t + flick * max(0, t - .7) ** 1.3 * 1.6
            pts.append(surf(a, z, max(.022, off + base)))
        b = len(vs); tw = R.uniform(-.35, .35)
        for i, (p, n) in enumerate(pts):
            t = i / N; d = (pts[min(i + 1, N)][0] - pts[max(i - 1, 0)][0]).normalized(); s = d.cross(n).normalized(); s = (s + n * tw * t).normalized(); r = w * (.55 + .45 * min(1, t * 4)) * (1 - .45 * t ** 2.5); up = n * r * .34
            for j, x in enumerate((-1, -.5, 0, .5, 1)):
                vs.append(p + s * x * r + up * (1 - x * x)); c = root.lerp(mid, min(1, t * 1.7)) if t < .6 else mid.lerp(tip, (t - .6) / .4); col.append(c * tint); 
        for i in range(N):
            for j in range(4): q = b + 5 * i + j; fs.append((q, q + 1, q + 6, q + 5)); uv.extend([(j / 4, 1 - i / N), ((j + 1) / 4, 1 - i / N), ((j + 1) / 4, 1 - (i + 1) / N), (j / 4, 1 - (i + 1) / N)])
    # layers from the nape up, so upper locks lie on top; tips jagged on purpose
    for li, (z0, cnt) in enumerate([(.2, 30), (.45, 32), (.68, 32), (.84, 32), (.93, 30), (.985, 24), (.9994, 18), (.99999, 9)]):
        cnt = int(cnt * S["n"])
        for i in range(cnt):
            az = 360 * i / cnt + R.uniform(-7, 7) + li * 5; end = S["drop"](az)
            if z0 < end + .3 and abs(((az + 180) % 360) - 180) < 62 and li < 2: continue  # nothing starts low on the forehead
            z1 = min(z0 - .28, end + R.uniform(-.5, 1) * S["jag"] + (.14 if R.random() < .25 else 0) + .035 * (5 - li) * (0 if li > 3 else 1))
            if li >= 5 and R.random() < .35: z1 = max(z1, .35)
            lock(az, z0, z1, S["w"] * R.uniform(.72, 1.25), S["vol"] * (.42 + .13 * min(li, 5)) * R.uniform(.8, 1.2), S["wave"] * R.uniform(.5, 1.3), R.uniform(0, 6.3), R.uniform(.78, 1.22), R.uniform(-.02, .16))
    for i in range(S["tuft"]):  # short tufts all over: they stand up, curl and flick out, which is what reads as fluffy
        az = R.uniform(0, 360); z0 = R.uniform(.12, .98) ** .7; end = S["drop"](az)
        if z0 < end + .3: continue
        lock(az + R.uniform(-10, 10), z0, max(end, z0 - R.uniform(.28, .62)), S["w"] * R.uniform(.6, 1.0), S["vol"] * R.uniform(.5, .95), S["wave"] * R.uniform(-1.1, 1.1), R.uniform(0, 6.3), R.uniform(.85, 1.42), R.uniform(.2, .7), 11, S["vol"] * .55)
    for i in range(S["fly"]): az = R.uniform(0, 360); z0 = R.uniform(.6, .97); lock(az, z0, min(z0 - .2, S["drop"](az) + R.uniform(-.1, .3)), S["w"] * R.uniform(.22, .4), S["vol"] * R.uniform(1.0, 1.5), S["wave"] * 1.6, R.uniform(0, 6.3), R.uniform(.9, 1.35), R.uniform(.05, .4))
    me = bpy.data.meshes.new("hair"); me.from_pydata(vs, [], fs); me.materials.append(material(bpy, "hair_" + style + str(seed))); o = bpy.data.objects.new("hair", me); sc.collection.objects.link(o); l = me.uv_layers.new()
    for i, q in enumerate(uv): l.data[i].uv = q
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(col): ca.data[i].color = (*c, 1)
    for p in me.polygons: p.use_smooth = True
    return o
