"""Natural messy hair: a few hundred thin wavy locks with painted strands and frayed tips, laid over the head from a crown whorl.
build(obj, mat, HC, sup, style, cols) -> object. cols = (root, mid, tip[, streak]) linear RGB vectors; a 4th colour adds coloured streaks. Our standard hair for every character."""
import math, random, os, tempfile
import numpy as np
from mathutils import Vector as V
from PIL import Image, ImageFilter
# drop(az) = how low a lock ends, in head heights from the centre (+up); az 0 = face, 90 = character's left
def _k(pts):  # smooth curve through (|az|, z)
    return lambda a: float(np.interp(abs((a + 180) % 360 - 180), [p[0] for p in pts], [p[1] for p in pts]))
STYLE = {
 "messy":  dict(drop=_k([(0, .3), (25, .3), (50, -.02), (80, -.62), (130, -.8), (180, -.86)]), part=-16, sweep=16, wave=9, curl=.13, vol=.24, w=.105, jag=.26, n=1.15, fly=70, tuft=230, dome=.24),
 "short":  dict(drop=_k([(0, .36), (30, .3), (55, .12), (80, -.12), (130, -.45), (180, -.62)]), part=-34, sweep=30, wave=7, curl=.08, vol=.18, w=.1, jag=.14, n=1.1, fly=50, tuft=170, dome=.2),
 "choppy": dict(drop=_k([(0, .28), (30, .24), (55, -.2), (80, -.72), (130, -.86), (180, -.92)]), part=10, sweep=-14, wave=6, curl=.07, vol=.21, w=.105, jag=.28, n=1.15, fly=60, tuft=200, dome=.23),
 "long":   dict(drop=_k([(0, .32), (28, .28), (38, .1), (43, -1.75), (56, -1.7), (64, -.95), (112, -.95), (126, -2.0), (180, -2.15)]), part=-8, sweep=10, wave=7, curl=.09, vol=.2, w=.115, jag=.1, n=1.3, fly=60, tuft=110, dome=.2),
 "curly":  dict(drop=_k([(0, .34), (30, .3), (55, -.05), (80, -.5), (130, -.72), (180, -.76)]), part=0, sweep=8, wave=26, curl=.2, vol=.34, w=.12, jag=.14, n=1.1, fly=80, tuft=300, dome=.26)}
_SL = _k([(0, .46), (28, .44), (50, .2), (72, .06), (95, -.3), (130, -.62), (180, -.72)])  # slicked back: the hairline shows, for tied-up styles
_BANG = _k([(0, .3), (26, .27), (48, .02), (62, -.3), (95, -.42), (130, -.62), (180, -.72)])
_TIED = dict(part=0, sweep=4, wave=3, curl=.02, vol=.11, w=.1, jag=.05, n=1.35, fly=22, tuft=40, dome=.12)
# extra(E) adds what a cap of falling locks cannot do: E.ball, E.tail, E.braid, E.spike, E.coils (see build)
def _spikes(E):
    for i in range(34):
        z = E.R.uniform(.5, .97); az = 360 * i * .381966 + E.R.uniform(-8, 8)
        if abs((az + 180) % 360 - 180) < 40 and z < .72: z = .8
        E.spike(az, z, .3 + .3 * z + E.R.uniform(-.05, .08), .15, .75)
def _hawk(E):
    for i in range(13): t = i / 12; E.spike(0 if t < .4 else 180, .88 + .119 * min(1, t / .4) ** .5 if t < .4 else 1 - ((t - .4) / .6) ** 2 * .75, .66 - .45 * abs(t - .3), .16, 1.5 if t < .4 else .5)
def _puffs(E): [E.ball((x * .66, .1, 5.36), .4, 120) for x in (-1, 1)]
def _buns(E): [E.ball((x * .44, .12, 5.6), .25, 70, 0) for x in (-1, 1)]
def _pony(E): E.ball((.16, .42, 5.42), .13, 24, 0); E.tail([(.16, .42, 5.42), (.5, .62, 6.25), (1.25, .6, 5.75), (.98, .5, 4.75), (1.12, .4, 4.05)], .25, 90, .05)
def _braids(E): [E.braid([(x * .6, -.02, 4.66), (x * .9, -.7, 4.5), (x * .68, -1.3, 4.1), (x * .6, -.8, 3.1)], .12) for x in (-1, 1)]
# ready colours: soft_hair.TINT["teal"]; add a 4th colour for streaks, e.g. TINT["black"] + ("#8a5cff",). No pink hair (owner).
TINT = dict(teal=("#0b4a52", "#16a0a6", "#7fe8dc"), blue=("#10246e", "#2a6cf0", "#a4dcff"), purple=("#34186e", "#7a45d8", "#c3a0ff"), red=("#5e0f12", "#c8281e", "#ff7a4a"), silver=("#7e8698", "#c6cedd", "#f6f9ff"),
            copper=("#6a2a0c", "#c8621e", "#ffb05a"), green=("#0e4a2a", "#26a85a", "#9cf0a0"), blonde=("#9a5a1c", "#f0a83c", "#ffdf90"), black=("#101018", "#26263a", "#4a4a68"), brown=("#3a2016", "#7d482d", "#b87646"))
STYLE.update({
 "spiky":  dict(drop=_k([(0, .42), (30, .36), (55, .1), (80, -.16), (130, -.45), (180, -.6)]), part=0, sweep=10, wave=6, curl=.05, vol=.16, w=.1, jag=.16, n=1.1, fly=20, tuft=60, dome=.14, extra=_spikes),
 "hawk":   dict(_TIED, drop=_k([(0, .5), (30, .46), (55, .2), (80, 0), (130, -.36), (180, -.5)]), vol=.06, jag=.03, extra=_hawk),
 "afro":   dict(drop=_k([(0, .4), (32, .38), (52, .1), (75, -.25), (130, -.5), (180, -.55)]), part=0, sweep=6, wave=24, curl=.16, vol=.3, w=.1, jag=.08, n=1.0, fly=0, tuft=80, dome=.2, extra=lambda E: E.coils(.17, 210, .34)),
 "puffs":  dict(_TIED, drop=_SL, extra=_puffs),
 "buns":   dict(_TIED, drop=_BANG, extra=_buns),
 "pony":   dict(_TIED, drop=_BANG, extra=_pony),
 "braids": dict(_TIED, drop=_SL, extra=_braids),
 "bob":    dict(drop=_k([(0, .3), (32, .28), (48, .12), (58, -1.02), (95, -1.12), (180, -1.05)]), part=0, sweep=3, wave=3, curl=.03, vol=.2, w=.11, jag=.07, n=1.4, fly=20, tuft=60, dome=.18),
 "swoop":  dict(drop=_k([(0, .4), (22, .37), (45, .2), (80, -.28), (130, -.6), (180, -.72)]), part=-48, sweep=40, wave=5, curl=.05, vol=.27, w=.12, jag=.12, n=1.25, fly=26, tuft=110, dome=.34),
 "waves":  dict(drop=_k([(0, .32), (28, .28), (46, .14), (58, -.5), (66, -1.75), (80, -1.8), (112, -1.5), (126, -2.1), (180, -2.3)]), part=-14, sweep=6, wave=12, curl=.13, vol=.26, w=.125, jag=.16, n=1.3, fly=50, tuft=170, dome=.24)})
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
    S = STYLE[style]; R = random.Random(seed); vs, fs, uv, col = [], [], [], []; root, mid, tip = cols[:3]; streak = cols[3] if len(cols) > 3 else None; R2 = random.Random(seed + 77); crown = V((.04, .16, 1))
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
        ribbon(pts, w, tint)
    def ribbon(pts, w, tint):
        N = len(pts) - 1; b = len(vs); tw = R.uniform(-.35, .35); hit = streak is not None and R2.random() < .24
        for i, (p, n) in enumerate(pts):
            t = i / N; d = (pts[min(i + 1, N)][0] - pts[max(i - 1, 0)][0]).normalized(); s = d.cross(n).normalized(); s = (s + n * tw * t).normalized(); r = w * (.55 + .45 * min(1, t * 4)) * (1 - .45 * t ** 2.5); up = n * r * .34
            for j, x in enumerate((-1, -.5, 0, .5, 1)):
                vs.append(p + s * x * r + up * (1 - x * x)); c = root.lerp(mid, min(1, t * 1.7)) if t < .6 else mid.lerp(tip, (t - .6) / .4); col.append((c.lerp(streak, min(1, .35 + t * 1.6)) if hit else c) * tint)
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
    class E: pass
    def rv():
        while True:
            q = V([R.uniform(-1, 1) for _ in range(3)])
            if .05 < q.length < 1: return q.normalized()
    def curve(p):
        p = [V(q) for q in p]
        def at(t):
            q = p[:]
            while len(q) > 1: q = [q[i].lerp(q[i + 1], t) for i in range(len(q) - 1)]
            return q[0]
        return at
    def ball(c, r, n, frizz=1):  # a round puff (frizz=1) or a neat wound bun (frizz=0)
        c = V(c)
        for i in range(n):
            a = rv(); u = a.cross(rv()).normalized(); k = R.uniform(.8, 1.04); arc = R.uniform(1.2, 2.0); pts = []
            if not frizz: u = (V((0, 0, 1)).cross(a) + V((0, 0, R.uniform(-.25, .25)))).normalized()
            for j in range(12): t = j / 11; d = a * math.cos(arc * t) + u * math.sin(arc * t); pts.append((c + d * r * (k + frizz * (.1 * math.sin(t * 13 + i) + .22 * max(0, t - .7))), d))
            ribbon(pts, r * R.uniform(.26, .4), R.uniform(.8, 1.3))
    def tail(path, r, n, wave=.05, prof=lambda t: math.sin(min(1, t * 2.6 + .28) * math.pi / 2) * (1 - .82 * t ** 3)):
        at = curve(path) if not callable(path) else path
        for i in range(n):
            th = R.uniform(0, 6.283); k = R.uniform(.5, 1) ** .5; ph = R.uniform(0, 6.3); end = R.uniform(.82, 1); pts = []
            for j in range(19):
                t = j / 18 * end; p = at(t); d = (at(min(1, t + .02)) - at(max(0, t - .02))).normalized(); s = d.cross(V((0, 1, .02))).normalized(); q = s.cross(d); o = s * math.cos(th) + q * math.sin(th); pts.append((p + o * r * k * prof(t) + s * wave * math.sin(ph + t * 11) * t, o))
            ribbon(pts, r * R.uniform(.3, .5), R.uniform(.78, 1.25))
    def braid(path, r, turns=3.4):
        at = curve(path)
        for m in range(3):
            ph = m * 2.0944
            def st(t, ph=ph): p = at(t); d = (at(min(1, t + .02)) - at(max(0, t - .02))).normalized(); s = d.cross(V((0, 1, .02))).normalized(); a = t * turns * 6.283 + ph; return p + s * r * math.sin(a) + s.cross(d) * r * .55 * math.sin(2 * a)
            tail(st, r * .85, 26, 0, lambda t: 1 - .35 * t)
        tail([at(.66), at(.8), at(.95), at(1) + V((0, 0, -.22))], r * 1.15, 44, .03)
    def spike(az, z, ln, r, up):  # a pointed tuft: many strands from a round foot to one tip
        p, n = surf(az, z, .02); d = (n + V((0, 0, up))).normalized(); s = d.cross(V((.3, 1, .1))).normalized(); q = s.cross(d); tip_ = p + d * ln + V((R.uniform(-.05, .05), R.uniform(-.05, .05), 0))
        for i in range(13):
            th = 6.283 * i / 13; o = s * math.cos(th) + q * math.sin(th); a = p - d * .06 + o * r; pts = []
            for j in range(9): t = j / 8; pts.append((a.lerp(tip_, t) + o * r * .5 * math.sin(t * math.pi), o))
            ribbon(pts, r * .55, R.uniform(.85, 1.25))
    def coils(r, n, lift):  # small round curls all over: an afro
        for i in range(n):
            z = 1 - 1.55 * (i + .5) / n; az = i * 137.508; 
            if z < S["drop"](az) + .06: continue
            p, m = surf(az, min(z, .9995), 0); ball(p + m * lift * R.uniform(.8, 1.12), r * R.uniform(.85, 1.2), 9)
    E.R, E.ball, E.tail, E.braid, E.spike, E.coils = R, ball, tail, braid, spike, coils
    if S.get("extra"): S["extra"](E)
    me = bpy.data.meshes.new("hair"); me.from_pydata(vs, [], fs); me.materials.append(material(bpy, "hair_" + style + str(seed))); o = bpy.data.objects.new("hair", me); sc.collection.objects.link(o); l = me.uv_layers.new()
    for i, q in enumerate(uv): l.data[i].uv = q
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(col): ca.data[i].color = (*c, 1)
    for p in me.polygons: p.use_smooth = True
    return o
