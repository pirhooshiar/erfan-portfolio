"""Dense, layered city for the titan/battle videos (all our own): bpyenv python blender/build_titancity.py [city tower]
-> assets/titan/city.glb, tower_base.glb, tower_mid.glb, tower_top.glb. Coordinates here are the shot's: x right, y up, z towards the camera.
Rule for every wide shot: foreground prop, street, houses on BOTH sides, landmark, skyline, mountains, sky. No bare floor meeting bare sky."""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "cast"))
import bpy, r6
OUT = os.path.join(HERE, "..", "assets", "titan"); os.makedirs(OUT, exist_ok=True)

_S = [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
def _cham():
    """Faces of a chamfered box: vertex (corner i, axis k) sits on the face normal to k."""
    ix = {(i, k): i * 3 + k for i in range(8) for k in range(3)}; F = []
    def order(ids, n):
        P = {j: [_S[j // 3][q] * (1.0 if q == j % 3 else 0.8) for q in range(3)] for j in ids}; c = [sum(P[j][q] for j in ids) / len(ids) for q in range(3)]
        u = [P[ids[0]][q] - c[q] for q in range(3)]; v = [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]]
        return sorted(ids, key=lambda j: math.atan2(sum((P[j][q] - c[q]) * v[q] for q in range(3)), sum((P[j][q] - c[q]) * u[q] for q in range(3))))
    for k in range(3):
        for s in (-1, 1): F.append(order([ix[i, k] for i in range(8) if _S[i][k] == s], [s if q == k else 0 for q in range(3)]))
    for i in range(8): F.append(order([ix[i, k] for k in range(3)], list(_S[i])))
    for i in range(8):
        for j in range(i + 1, 8):
            d = [q for q in range(3) if _S[i][q] != _S[j][q]]
            if len(d) == 1: a, b = [q for q in range(3) if q != d[0]]; F.append(order([ix[i, a], ix[i, b], ix[j, a], ix[j, b]], [0 if q == d[0] else _S[i][q] for q in range(3)]))
    return F
CF = _cham(); BF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


class Geo:
    def __init__(s): s.m = {}; s.o = (0, 0, 0); s.a = 0
    def at(s, x=0, y=0, z=0, yaw=0): s.o, s.a = (x, y, z), math.radians(yaw); return s
    def add(s, m, V, F):
        vs, fs = s.m.setdefault(m, ([], [])); n = len(vs); c, d = math.cos(s.a), math.sin(s.a)
        vs += [(s.o[0] + c * x + d * z, -(s.o[2] - d * x + c * z), s.o[1] + y) for x, y, z in V]; fs += [tuple(i + n for i in f) for f in F]
    def box(s, m, size, c, ch=0.0, rx=0, ry=0, rz=0):
        h = [q / 2 for q in size]
        V = [tuple(_S[i][q] * (h[q] if q == k else h[q] - min(ch, h[q] * .45)) for q in range(3)) for i in range(8) for k in range(3)] if ch else [tuple(a * b for a, b in zip(t, h)) for t in _S]
        s.add(m, [tuple(p + q for p, q in zip(rot(v, rx, ry, rz), c)) for v in V], CF if ch else BF)
    def cyl(s, m, r, h, c, n=10, r2=None, rx=0, rz=0):
        r2 = r if r2 is None else r2; V = []
        for k in range(n): a = 2 * math.pi * k / n; V += [(r * math.cos(a), -h / 2, r * math.sin(a)), (r2 * math.cos(a), h / 2, r2 * math.sin(a))]
        F = [(2 * k, 2 * k + 1, (2 * k + 3) % (2 * n), (2 * k + 2) % (2 * n)) for k in range(n)] + [tuple(range(0, 2 * n, 2)), tuple(range(2 * n - 1, 0, -2))]
        s.add(m, [tuple(p + q for p, q in zip(rot(v, rx, 0, rz), c)) for v in V], F)
    def blob(s, m, r, c, seed=0, sq=(1, 1, 1), j=.16):
        rng = random.Random(seed); t = (1 + 5 ** .5) / 2; V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
        F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; mid = {}; V = list(V); G2 = []
        def md(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: V.append(tuple((p + q) / 2 for p, q in zip(V[a], V[b]))); mid[k] = len(V) - 1
            return mid[k]
        for a, b, d in F: x, y, z = md(a, b), md(b, d), md(d, a); G2 += [(a, x, z), (b, y, x), (d, z, y), (x, y, z)]
        W = []
        for v in V: l = math.sqrt(sum(q * q for q in v)); k = r * (1 + (rng.random() - .5) * 2 * j) / l; W.append(tuple(q * k * f + e for q, f, e in zip(v, sq, c)))
        s.add(m, W, G2)
    def build(s, root):
        for m, (V, F) in s.m.items():
            me = bpy.data.meshes.new(m); me.from_pydata(V, [], F); me.validate(); me.update(); o = bpy.data.objects.new("C_" + m, me); bpy.context.collection.objects.link(o); o.parent = root
            col, rough, em = PAL[m]; me.materials.append(r6.mat(m, col, rough, 0.0, col if em else None, em or 1.0))


def rot(v, rx, ry, rz):
    x, y, z = v
    if rx: a = math.radians(rx); y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    if ry: a = math.radians(ry); x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    if rz: a = math.radians(rz); x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    return x, y, z


PAL = {k: (v[0], v[1] if len(v) > 1 else .8, v[2] if len(v) > 2 else 0) for k, v in {
    "wbrick0": ("#c96a4a",), "wbrick1": ("#d8a35c",), "wbrick2": ("#a5604e",), "cbrick0": ("#c96a4a",), "cbrick1": ("#d8a35c",), "cbrick2": ("#8f5a4c",), "cplas0": ("#f0dcb4",), "cplas1": ("#7fc0c4",), "cplas2": ("#e8b0a0",), "cplas3": ("#f3efe4",), "cplas4": ("#a8c890",),
    "cstone": ("#cfc6b6",), "cstoned": ("#9f988c",), "ctrim": ("#fbf6ea", .6), "cwood": ("#8a5a36",), "cwoodd": ("#5c3b26",), "cglass": ("#5d9ec4", .15), "cglow": ("#ffd98a", .4, 1.2), "cdark": ("#2d3340", .6),
    "croofa": ("#d86a3a",), "croofb": ("#c25730",), "croofc": ("#e07f4a",), "croofd": ("#3f8088",), "croofe": ("#4e96a0",), "cred": ("#e0473c", .6), "cwhite": ("#fbf8f0", .6), "cblue": ("#3f7fe0", .6), "cyel": ("#f6bf3a", .6), "cteal": ("#2fb5a5", .6), "cpurp": ("#8a62d8", .6),
    "cleaf0": ("#5fae3c",), "cleaf1": ("#82c84a",), "cleaf2": ("#3f8a3a",), "cmap0": ("#f2953a",), "cmap1": ("#f7b84a",), "cpave": ("#e2d5bd",), "cpaved": ("#cdbd9f",), "cpavel": ("#efe6d4",), "croad": ("#7d8290",), "cmount": ("#7f9cc4",), "cmountd": ("#6a86b2",), "csnow": ("#f7fbff",), "chill": ("#7cbb5a",), "chilld": ("#66a64c",),
    "cfara": ("#a9c4dc",), "cfarb": ("#c4d3e4",), "cfarc": ("#e4cdb8",), "ctire": ("#22252c", .7), "cgold": ("#f0b030", .35), "cmetal": ("#8b97a6", .4)}.items()}
FL = ("cred", "cyel", "cwhite", "cpurp")


def roof(g, w, d, y, rise, tones, rng):
    """Gable roof along the front (ridge along x), stepped tile rows on both slopes, ridge cap, gable triangles."""
    n = 6; run = d / 2 + .5; ang = math.degrees(math.atan2(rise, run)); L = math.hypot(rise, run)
    for sgn in (1, -1):
        for i in range(n):
            t = (i + .5) / n; k = max(4, int(w / 1.0))
            for j in range(k):
                g.box(rng.choice(tones), ((w + .8) / k - .05, .2, L / n + .16), (-(w + .8) / 2 + (j + .5) * (w + .8) / k, y + rise * t + .06 * rng.random(), sgn * run * (1 - t)), rx=sgn * (ang - 5), ch=.05)
    g.cyl("croofb", .22, w + 1, (0, y + rise + .12, 0), 6, rz=90)


def window(g, x, y, z, w=1.3, h=1.7, shutter=None, flowers=False, lit=False, rng=random):
    g.box("ctrim", (w + .34, h + .34, .16), (x, y, z), ch=.05); g.box("cglow" if lit else "cglass", (w, h, .1), (x, y, z + .07)); g.box("ctrim", (.1, h, .1), (x, y, z + .13)); g.box("ctrim", (w, .1, .1), (x, y + .1, z + .13))
    g.box("cstone", (w + .7, .18, .42), (x, y - h / 2 - .22, z + .12), ch=.05)
    if shutter:
        for s in (-1, 1): g.box(shutter, (.5, h + .1, .12), (x + s * (w / 2 + .44), y, z + .08), ch=.04); [g.box("cdark", (.36, .04, .05), (x + s * (w / 2 + .44), y - h / 2 + .3 + k * .36, z + .15)) for k in range(4)]
    if flowers:
        g.box("cwood", (w + .4, .34, .4), (x, y - h / 2 - .05, z + .4), ch=.05)
        for k in range(4): g.blob("cleaf1", .24, (x - w / 2 + .15 + k * w / 3.2, y - h / 2 + .2, z + .45), k); g.blob(rng.choice(FL), .13, (x - w / 2 + .2 + k * w / 3.2, y - h / 2 + .4, z + .55), k + 9)


def awning(g, x, y, z, w, col, d=1.7):
    n = max(4, int(w / .6)); q = w / n
    for k in range(n):
        m = col if k % 2 else "cwhite"; X = x - w / 2 + (k + .5) * q; g.box(m, (q, .1, d + .2), (X, y, z + d / 2), rx=24); g.box(m, (q * .96, .42, .08), (X, y - .55, z + d * .96), ch=.03)


def sign(g, x, y, z, kind, col):
    """Hanging shop sign: an icon, never words."""
    g.box("cdark", (.1, .1, 1.5), (x, y + .75, z + .7)); g.cyl(col, .72, .16, (x, y, z + .95), 14, rz=90); r = lambda m, s, o: g.box(m, (.26, *s), (x, y + o[0], z + .95 + o[1]), ch=.05)
    if kind == 0: r("cyel", (.34, .8), (0, 0))
    elif kind == 1: r("cwhite", (.7, .4), (-.05, 0)); r("cred", (.2, .2), (.42, 0))
    elif kind == 2: g.cyl("cyel", .4, .24, (x, y, z + .95), 5, rz=90)
    else: r("cwhite", (.24, .8), (0, 0)); r("cwhite", (.8, .24), (0, 0))


def ivy(g, x0, x1, y0, y1, z, seed, n=26):
    rng = random.Random(seed)
    for k in range(n):
        t = rng.random(); x = x0 + (x1 - x0) * rng.random(); y = y0 + (y1 - y0) * t * (.55 + .45 * abs(math.sin(x * 1.7)))
        g.blob(rng.choice(("cleaf0", "cleaf1", "cleaf2")), .3 + .3 * rng.random(), (x, y, z + .05), seed * 100 + k, (1, 1, .55))
        if rng.random() < .2: g.blob(rng.choice(FL), .14, (x, y, z + .4), k)


def house(g, w, d, fl, seed, shop=True):
    """One house in its own frame: front at local z = 0, facing +z, floor heights 3.6."""
    rng = random.Random(seed); body = rng.choice(("wbrick0", "wbrick1", "wbrick2", "cplas0", "cplas1", "cplas2", "cplas3", "cplas4")); H = 4.2 + (fl - 1) * 3.5; col = rng.choice(("cred", "cblue", "cteal", "cyel", "cpurp")); sh = rng.choice(("cteal", "cblue", "cred", "cleaf2", None))
    zc = -d / 2; g.box(body, (w, H, d), (0, H / 2, zc), ch=.12); g.box("cstone", (w + .3, .9, d + .3), (0, .45, zc), ch=.1)
    for s in (-1, 1):  # corner stones
        for k in range(int(H / .8)): g.box("ctrim", (.6 if k % 2 else .85, .62, .2), (s * (w / 2 - .3), .95 + k * .8, .04), ch=.05)
    for f in range(1, fl): g.box("ctrim", (w + .3, .26, .4), (0, 4.0 + (f - 1) * 3.5, .05), ch=.06)
    n = max(2, int(w / 2.7)); xs = [-w / 2 + w * (k + .5) / n for k in range(n)]
    if shop:
        g.box("cwoodd", (w - 1.4, 3.1, .3), (0, 1.95, .1), ch=.08); g.box("cglow", (w * .5, 1.9, .2), (-w * .14, 2.0, .2)); [g.box("cwood", (.12, 2, .2), (-w * .39 + k * w * .125, 2.0, .28)) for k in range(5)]
        g.box(col, (1.35, 2.7, .2), (w * .29, 1.75, .24), ch=.06); g.box("cglow", (.8, .9, .1), (w * .29, 2.3, .36)); g.blob("cgold", .1, (w * .29 + .45, 1.6, .4)); awning(g, 0, 3.95, .1, w - .8, col); sign(g, -w / 2 + .5, 5.3, 0, rng.randrange(4), col)
        for k in range(4): g.box("cwood", (.75, .5, .6), (-w * .36 + k * .8, .35, 1.1), ch=.05, rx=12); [g.blob(rng.choice(("cred", "cyel", "cleaf1", "cmap0")), .17, (-w * .36 + k * .8 + dx, .66, 1.05 + dz), k) for dx in (-.2, .05, .25) for dz in (-.12, .15)]
    else:
        g.box("cstoned", (2.2, 3.3, .3), (0, 2.0, .1), ch=.1); g.box(col, (1.5, 2.7, .2), (0, 1.8, .24), ch=.06); g.blob("cgold", .1, (.5, 1.7, .4)); g.box("cstone", (2.8, .3, 1.2), (0, .15, .8), ch=.06)
        for x in xs:
            if abs(x) > 1.8: window(g, x, 2.3, .05, shutter=sh, flowers=True, rng=rng)
        for s in (-1, 1): g.cyl("cwood", .45, .8, (s * 1.9, .4, .9), 8, .55); g.blob("cleaf0", .75, (s * 1.9, 1.4, .9), seed + s, (1, 1.2, 1))
    for f in range(1, fl):
        y = 5.9 + (f - 1) * 3.5; bal = rng.random() < .4
        for i, x in enumerate(xs): window(g, x, y, .05, shutter=sh, flowers=not bal and rng.random() < .55, lit=rng.random() < .22, rng=rng)
        if bal:
            bw = w * .72; g.box("cstone", (bw, .22, 1.3), (0, y - 1.35, .65), ch=.06); g.box("cdark", (bw, .1, .1), (0, y - .3, 1.25)); [g.box("cdark", (.07, .95, .07), (-bw / 2 + .1 + k * (bw - .2) / 12, y - .8, 1.25)) for k in range(13)]
            for k in range(3): g.blob(rng.choice(("cleaf0", "cleaf1")), .4, (-bw / 3 + k * bw / 3, y - .95, 1.0), k + seed)
    if rng.random() < .6: ivy(g, -w / 2, -w / 2 + w * .5, 1.2, H * .95, 0, seed)
    if rng.random() < .55:
        rise = 2.6 + rng.random() * 1.4; roof(g, w, d, H, rise, rng.choice((("croofa", "croofb", "croofc"), ("croofa", "croofc"), ("croofd", "croofe"))), rng)
        for s in (-1, 1): g.add(body, [(s * w / 2, H, 0), (s * w / 2, H, -d), (s * w / 2, H + rise, -d / 2), (s * (w / 2 - .3), H, 0), (s * (w / 2 - .3), H, -d), (s * (w / 2 - .3), H + rise, -d / 2)], [(0, 1, 2), (3, 5, 4)] if s > 0 else [(0, 2, 1), (3, 4, 5)])
        # the roof block above is centred on z = 0: moved back in place by house_at()
        g.box("cbrick0", (.9, 2.6, .9), (w * .28, H + rise * .8, -d * .3), ch=.08); g.box("cstoned", (1.15, .25, 1.15), (w * .28, H + rise * .8 + 1.35, -d * .3), ch=.05)
    else:
        g.box("ctrim", (w + .8, .5, d + .8), (0, H + .15, zc), ch=.12); [g.box("cstone", (.4, .5, .5), (-w / 2 + .3 + k * (w - .6) / max(1, int(w)), H - .3, .2), ch=.08) for k in range(int(w) + 1)]; g.box(body, (w + .2, .9, .4), (0, H + .8, .1), ch=.08); k = rng.randrange(3)
        if k == 0:
            [g.cyl("cwoodd", .12, 1.8, (dx, H + 1.3, zc + dz), 5) for dx in (-1, 1) for dz in (-1, 1)]; g.cyl("cwood", 1.7, 2.5, (0, H + 3.4, zc), 12); [g.cyl("cmetal", 1.76, .14, (0, H + 2.6 + q, zc), 12) for q in (0, .8, 1.6)]; g.cyl("croofb", 2.0, 1.3, (0, H + 5.3, zc), 12, .1)
        elif k == 1:
            for q in range(9): g.blob(rng.choice(("cleaf0", "cleaf1", "cmap0")), .7 + .5 * rng.random(), (-w / 2 + .8 + q * (w - 1.6) / 8, H + 1.3, -.8 - rng.random()), q + seed)
            g.box(col, (w * .5, .15, 2.2), (0, H + 3.2, zc), ch=.05); [g.cyl("cwood", .08, 2.8, (s * w * .23, H + 1.8, zc + q), 5) for s in (-1, 1) for q in (-.9, .9)]
        else:
            g.box("cmetal", (1.8, 1.2, 1.4), (-w * .2, H + 1.0, zc), ch=.08); g.cyl("cwhite", .1, 3.5, (w * .25, H + 2.2, zc), 5); g.box(col, (1.5, .9, .06), (w * .25 + .8, H + 3.4, zc))
    return H


def tree(g, x, z, s=1.0, tones=("cleaf0", "cleaf1", "cleaf2"), seed=0):
    rng = random.Random(seed); g.at(x, 0, z, seed * 40); g.cyl("cwoodd", .34 * s, 3.4 * s, (0, 1.7 * s, 0), 7, .2 * s); g.box("cstone", (2.2, .4, 2.2), (0, .2, 0), ch=.1)
    for k in range(9): a = k * 2.4; r = (0 if k == 0 else 1.25) * s; g.blob(tones[k % len(tones)], (1.0 + .45 * rng.random()) * s, (r * math.cos(a), (4.2 + 1.2 * rng.random() + (.9 if k < 3 else 0)) * s, r * math.sin(a)), seed * 20 + k, (1, .85, 1), .2)


def lamp(g, x, z, col):
    g.at(x, 0, z); g.cyl("cstoned", .35, .6, (0, .3, 0), 8, .25); g.cyl("cdark", .11, 5.4, (0, 3, 0), 7); g.box("cdark", (1.6, .1, .1), (0, 5.2, 0))
    for s in (-1, 1): g.cyl("cglow", .26, .55, (s * .75, 4.8, 0), 7, .32); g.cyl("cdark", .38, .2, (s * .75, 5.16, 0), 7, .1)
    g.box(col, (.85, 1.9, .06), (.55, 3.4, .05)); g.cyl("cyel", .24, .09, (.55, 3.6, .06), 5, rx=90); g.box("cdark", (1.0, .07, .07), (.5, 4.38, .05)); g.blob("cleaf1", .34, (0, 4.2, 0), 3); g.blob("cred", .16, (.1, 4.3, .3), 2)


def car(g, x, z, yaw, col):
    g.at(x, 0, z, yaw); g.box(col, (2.3, .85, 4.6), (0, .85, 0), ch=.2); g.box(col, (1.95, .8, 2.3), (0, 1.6, -.2), ch=.22); g.box("cglass", (1.7, .55, 2.36), (0, 1.62, -.2), ch=.1); g.box("cglass", (2.0, .5, 1.8), (0, 1.62, -.2), ch=.1); g.box("cwhite", (2.36, .16, 4.66), (0, .62, 0), ch=.05); g.box("cmetal", (1.3, .3, .1), (0, .82, 2.3))
    for sx in (-1, 1):
        g.box("cglow", (.42, .3, .12), (sx * .78, .95, 2.28), ch=.05); g.box("cred", (.42, .26, .12), (sx * .78, .95, -2.28), ch=.05)
        for sz in (-1.4, 1.4): g.cyl("ctire", .48, .36, (sx * 1.05, .48, sz), 12, rz=90); g.cyl("cwhite", .25, .4, (sx * 1.06, .48, sz), 8, rz=90)


def stall(g, x, z, yaw, col, seed):
    rng = random.Random(seed); g.at(x, 0, z, yaw); g.box("cwood", (3.8, 1.2, 1.5), (0, .65, 0), ch=.08); [g.box("cwoodd", (.06, 1.1, .05), (-1.7 + k * .42, .65, .77)) for k in range(9)]; g.box("ctrim", (4.1, .14, 1.8), (0, 1.3, 0), ch=.04)
    for sx in (-1, 1):
        for sz in (-.7, .7): g.cyl("cwoodd", .08, 3.2, (sx * 1.85, 1.6, sz), 5)
    awning(g, 0, 3.45, -.95, 4.4, col, 2.2)
    for k in range(4):
        m = ("cred", "cmap0", "cyel", "cleaf1", "cpurp")[rng.randrange(5)]; g.box("cwoodd", (.82, .2, 1.0), (-1.4 + k * .93, 1.45, .1), ch=.03, rx=10); [g.blob(m, .15, (-1.65 + k * .93 + (q % 3) * .24, 1.66, -.15 + (q // 3) * .28), q) for q in range(9)]


def barrel(g, x, z, r=.5): g.at(x, 0, z); g.cyl("cwood", r, .65, (0, .33, 0), 10, r * 1.15); g.cyl("cwood", r * 1.15, .65, (0, .97, 0), 10, r); [g.cyl("cmetal", r * 1.12, .09, (0, q, 0), 10) for q in (.25, 1.05)]
def crate(g, x, z, y=0, s=1.1, yaw=0): g.at(x, y, z, yaw); g.box("cwood", (s * .92,) * 3, (0, s / 2, 0)); [g.box("cwoodd", q, p, ch=.03) for sy in (0, 1) for q, p in (((s, .14, .14), (0, .07 + sy * (s - .14), s / 2 - .05)), ((s, .14, .14), (0, .07 + sy * (s - .14), .05 - s / 2)), ((.14, .14, s), (s / 2 - .05, .07 + sy * (s - .14), 0)), ((.14, .14, s), (.05 - s / 2, .07 + sy * (s - .14), 0)))]; [g.box("cwoodd", (.14, s, .14), (a * (s / 2 - .05), s / 2, b * (s / 2 - .05)), ch=.03) for a in (-1, 1) for b in (-1, 1)]


def flags(g, p, q, sag, seed, n=13):
    """A string of flags between two points."""
    g.at(); cols = ("cred", "cyel", "cteal", "cwhite", "cblue", "cmap0"); P = [tuple(a + (b - a) * k / n for a, b in zip(p, q)) for k in range(n + 1)]; P = [(x, y - sag * 4 * (k / n) * (1 - k / n), z) for k, (x, y, z) in enumerate(P)]; yaw = math.degrees(math.atan2(-(q[2] - p[2]), q[0] - p[0]))
    for k in range(n):
        a, b = P[k], P[k + 1]; L = math.dist(a, b); c = [(u + v) / 2 for u, v in zip(a, b)]; g.box("cdark", (L, .06, .06), tuple(c), ry=yaw, rz=0); w = L * .36
        V = [rot(v, 0, yaw, 0) for v in ((-w, 0, .02), (w, 0, .02), (0, -.95, .02), (-w, 0, -.02), (w, 0, -.02), (0, -.95, -.02))]; g.add(cols[(k + seed) % 6], [tuple(i + j for i, j in zip(v, c)) for v in V], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])


def lighthouse(g, x, z, s=1.0):
    g.at(x, 0, z); n = 9
    g.cyl("cstoned", 8 * s, 3 * s, (0, 1.5 * s, 0), 16, 7 * s); g.cyl("cstone", 6.4 * s, 2 * s, (0, 4 * s, 0), 16, 6 * s)
    for k in range(n): a, b = 5.2 - k * .27, 5.2 - (k + 1) * .27; g.cyl("cwhite" if k % 2 else "cred", a * s, 4 * s, (0, (7 + k * 4) * s, 0), 18, b * s)
    for k in range(0, n, 2): g.box("cglow", (1.1 * s, 1.8 * s, .5 * s), (0, (7 + k * 4) * s, (5.0 - k * .27) * s), ch=.1)
    y = (5 + n * 4) * s; g.cyl("cstone", 4.4 * s, .9 * s, (0, y + .4 * s, 0), 18); [g.cyl("cdark", .1 * s, 1.6 * s, (4 * s * math.cos(a * .35), y + 1.6 * s, 4 * s * math.sin(a * .35)), 4) for a in range(18)]; g.cyl("cglow", 2.1 * s, 3.4 * s, (0, y + 2.6 * s, 0), 12)
    [g.cyl("cdark", .14 * s, 3.4 * s, (2.2 * s * math.cos(a * .785), y + 2.6 * s, 2.2 * s * math.sin(a * .785)), 4) for a in range(8)]; g.cyl("croofd", 3.2 * s, 3 * s, (0, y + 5.8 * s, 0), 14, .2 * s); g.blob("cgold", .6 * s, (0, y + 7.6 * s, 0))


def balloon(g, x, y, z, s, a, b):
    g.at(x, y, z); n = 12
    for k in range(n):  # striped gores
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; R = [(0, 3.2), (1.6, 2.9), (2.7, 1.9), (3.1, .5), (2.7, -1.1), (1.5, -2.7), (.7, -3.5)]
        V = [(r * s * math.cos(t), h * s, r * s * math.sin(t)) for r, h in R for t in (a0, a1)]; g.add(a if k % 2 else b, V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(R) - 1)])
    g.box("cwood", (1.1 * s, .9 * s, 1.1 * s), (0, -5.4 * s, 0), ch=.1); [g.box("cdark", (.05, 1.7 * s, .05), (p * .5 * s, -4.3 * s, q * .5 * s)) for p in (-1, 1) for q in (-1, 1)]


def mountains(g):
    rng = random.Random(5); g.at()
    for i in range(26):
        a = -math.pi * (.02 + .96 * i / 25); R = 150 + 25 * (i % 2); x, z = R * math.cos(a), R * math.sin(a); h = 34 + 30 * rng.random(); r = 30 + 10 * rng.random(); n = 7; ph = rng.random() * 6
        ring = lambda t: [(x + r * (1 - t) * (.85 + .3 * ((k * 7 + i) % 3) / 2) * math.cos(ph + 2 * math.pi * k / n), h * t + (0 if t == 0 else (k % 2) * 3), z + r * (1 - t) * math.sin(ph + 2 * math.pi * k / n)) for k in range(n)]
        A, B2, top = ring(0), ring(.62), (x, h, z); q = lambda k: (k + 1) % n; g.add("cmount" if i % 2 else "cmountd", A + B2, [(k, n + k, n + q(k), q(k)) for k in range(n)]); g.add("csnow", B2 + [top], [(k, n, q(k)) for k in range(n)])
    for i in range(30):
        a = -math.pi * (-.06 + 1.12 * i / 29); R = 105 + 12 * (i % 3); g.blob("chill" if i % 2 else "chilld", 17 + 6 * rng.random(), (R * math.cos(a), -5, R * math.sin(a)), i, (1.3, .9, 1), .08)


def skyline(g):
    """Middle distance: simple houses and towers in softer colours, two rows deep, all round the back."""
    rng = random.Random(11)
    for row, (R, lo, hi) in enumerate(((66, 13, 24), (84, 20, 36))):
        for i in range(30):
            a = -math.pi * (-.08 + 1.16 * i / 29); w = 7 + 4 * rng.random(); h = lo + (hi - lo) * rng.random(); g.at(R * math.cos(a), 0, R * math.sin(a) - 4, 90 - math.degrees(-a) + 180 if False else math.degrees(math.atan2(-math.cos(a), -math.sin(a))))
            g.box(rng.choice(("cfara", "cfarb", "cfarc", "cplas0") if row else ("cplas3", "cfarc", "cplas2", "cfara")), (w, h, 8), (0, h / 2, 0), ch=.2)
            for y in range(2, int(h) - 2, 3): [g.box("cglow" if rng.random() < .2 else "cglass", (1.1, 1.5, .1), (-w / 2 + w * (k + .5) / 4, y + 1, 4.05)) for k in range(4)]
            if rng.random() < .55: g.cyl(rng.choice(("croofa", "croofd", "croofc")), w * .72, 4.5, (0, h + 2.2, 0), 4 if rng.random() < .6 else 12, .15)
            else: g.box("ctrim", (w + .6, .6, 8.6), (0, h + .2, 0), ch=.1); g.cyl("cwoodd", 1.2, 2.4, (1, h + 1.6, 0), 9)


def ground(g):
    g.at(); rng = random.Random(2); g.box("cpaved", (240, .4, 240), (0, -.42, -20)); q = 2.6
    for i in range(-9, 10):  # hand-laid plaza slabs, three tones, tiny height steps
        for j in range(-26, 13):
            if abs(i) <= 2 and j < -4: continue
            g.box(rng.choice(("cpave", "cpave", "cpavel", "cpaved")), (q - .1, .3, q - .1), (i * q, -.15 + rng.random() * .03, j * q), ch=.05)
    g.box("croad", (12.6, .3, 60), (0, -.17, -41)); [g.box("cwhite", (.35, .02, 1.8), (0, 0, -14 - k * 3.6)) for k in range(14)]; [g.box("cstone", (.5, .4, 60), (s * 6.5, .02, -41), ch=.08) for s in (-1, 1)]; [g.box("cwhite", (1.0, .02, 2.6), (-5.4 + k * 1.8, .0, -11.8)) for k in range(7)]
    for k in range(28): a = 2 * math.pi * k / 28; g.box("croofa" if k % 2 else "cteal", (1.6, .06, .8), (8.2 * math.cos(a), .02, 8.2 * math.sin(a)), ry=-math.degrees(a) + 90)


def city(root):
    g = Geo(); ground(g); mountains(g); skyline(g); rng = random.Random(7)
    def row(side, z0, z1, x, seed):
        z = z0
        while z > z1:
            w = rng.choice((7.5, 8.5, 9.5)); d = 9; yaw = -90 * side; g.at(side * x, 0, z - w / 2, yaw); put(g, w, d, rng.choice((3, 3, 4, 4, 5)), seed + int(-z * 3), rng.random() < .62); z -= w + .25
    def put(g, w, d, fl, seed, shop):  # house, with its roof (built round z = 0) moved back over the walls
        o, a = g.o, g.a; keep = roof_back[0]; roof_back[0] = -d / 2; house(g, w, d, fl, seed, shop); roof_back[0] = keep; g.o, g.a = o, a
    row(-1, 34, -14, 17.5, 100); row(1, 34, -14, 17.5, 300); row(-1, -14.5, -58, 11.5, 500); row(1, -14.5, -58, 11.5, 700)
    for s in (-1, 1): g.at(s * 16.8, 0, -14.6, 0); put(g, 10, 9, 4, 40 + s, True)
    lighthouse(g, 0, -66, .95)
    for x, z, s, m, k in ((-13.2, 12, 1.1, 0, 1), (13.4, 7, 1.15, 1, 2), (-13.4, -5, 1.2, 1, 3), (13.2, -9, 1.05, 0, 4), (-8.6, -22, .9, 0, 5), (8.6, -29, .95, 1, 6), (-8.7, -38, .95, 1, 7), (8.7, -46, .9, 0, 8)): tree(g, x, z, s, ("cmap0", "cmap1", "cmap0") if m else ("cleaf0", "cleaf1", "cleaf2"), k)
    for k, (x, z) in enumerate(((-11, 3), (11, 0), (-7.6, -15), (7.6, -15), (-7.6, -30), (7.6, -37), (-11, 17), (11, 14))): lamp(g, x, z, ("cred", "cblue", "cteal", "cpurp")[k % 4])
    for x, z, y, c in ((-3.2, -20, 176, "cyel"), (3.3, -26, 4, "cred"), (-3.1, -33, 180, "cblue"), (3.2, -39, 2, "cteal")): car(g, x, z, y, c)
    stall(g, -12.6, 8, 78, "cred", 1); stall(g, 12.6, 2.6, -82, "cteal", 2); stall(g, -12.4, -9.6, 60, "cyel", 3); stall(g, 12.4, -13, -35, "cpurp", 4)
    for x, z in ((-10.6, 10.4), (-10.2, 11.5), (11, 5.2), (10.4, -11), (-10.4, -7)): barrel(g, x, z)
    for x, z, y, yw in ((11.2, 6.7, 0, 12), (11.3, 6.6, 1.1, 30), (12.3, 5.6, 0, -8), (-11.4, -7.2, 0, 20), (-10.8, 5.4, 0, 8), (-11.6, 5.0, 0, -12), (-11.2, 5.2, 1.1, 25)): crate(g, x, z, y, 1.1, yw)
    for k, (z, h) in enumerate(((-13, 13.5), (-20, 12.5), (-28, 13.5), (-37, 12.5), (-47, 13))): flags(g, (-11.4, h, z), (11.4, h + 1.0, z - 2), 1.6, k, 15)
    for k, (a, b) in enumerate((((-17, 13, 6), (-11, 9.5, -14)), ((17, 13, 4), (11, 9.5, -14)))): flags(g, a, b, 1.4, k + 2, 14)
    for x, y, z, s, a, b in ((-24, 44, -70, 1.7, "cred", "cyel"), (27, 52, -84, 1.9, "cteal", "cwhite"), (-48, 58, -92, 1.5, "cpurp", "cyel"), (13, 38, -50, .8, "cmap0", "cwhite")): balloon(g, x, y, z, s, a, b)
    g.build(root)


roof_back = [0]
_roof = roof
def roof(g, w, d, y, rise, tones, rng):  # noqa: F811  (house walls run from z = 0 to -d; slide the roof back over them)
    ox, oy, oz = g.o; k = roof_back[0]; g.o = (ox + math.sin(g.a) * k, oy, oz + math.cos(g.a) * k); _roof(g, w, d, y, rise, tones, rng); g.o = (ox, oy, oz)


# the tower that gets punched: stump stays, the middle bursts, the top falls over
TW = 5.0
def ring(g, y, h, jag=0, seed=0):
    """One stretch of hollow brick tower, single bricks, optional broken upper edge."""
    rng = random.Random(seed); rows = int(h / .5)
    for j in range(rows):
        for side in range(4):
            for i in range(5):
                x = -TW / 2 + .5 + i * 1.0 + (.25 if j % 2 else -.0)
                if jag and j > rows - jag and rng.random() < (j - rows + jag) / jag * .9: continue
                p = rot((x - .1, 0, TW / 2 - .2), 0, side * 90, 0); g.box(rng.choice(("cbrick0", "cbrick0", "cbrick1", "cbrick2")), (.96, .46, .42), (p[0], y + j * .5 + .25, p[2]), ch=.05, ry=side * 90)
def tower_base(root):
    g = Geo(); g.box("cstone", (TW + .8, 1.1, TW + .8), (0, .55, 0), ch=.15); ring(g, 1.1, 2.6, 3, 1); g.box("cwoodd", (1.7, 2.4, .5), (0, 1.9, TW / 2), ch=.08); g.box("cteal", (1.3, 2.1, .5), (0, 1.8, TW / 2 + .06), ch=.06); [g.box("cdark", (TW - 1, .2, TW - 1), (0, 1.4, 0))]; ivy(g, -2.4, -.8, 1, 3.4, TW / 2, 4, 12); g.build(root)
def tower_mid(root):
    g = Geo(); ring(g, 2.4, 5.1, 0, 2); [window(g, 0, 5.0, TW / 2 + .02, flowers=True, shutter="cteal")]; g.at(yaw=90); window(g, 0, 5.0, TW / 2 + .02, shutter="cteal"); g.at(yaw=-90); window(g, 0, 5.0, TW / 2 + .02, shutter="cteal"); g.at(); g.box("cdark", (TW - .9, .2, TW - .9), (0, 7.3, 0)); ivy(g, -2.4, -.6, 2.4, 6.5, TW / 2, 5, 16); g.build(root)
def tower_top(root):  # origin at its own base centre (y = 7.5 in the tower)
    g = Geo(); g.box("ctrim", (TW + .6, .5, TW + .6), (0, .2, 0), ch=.12); ring(g, .4, 2.6, 0, 3)
    for y in (0, 90, 180, 270): g.at(yaw=y); g.cyl("cwhite", 1.05, .2, (0, 1.75, TW / 2 + .06), 18, rx=90); g.cyl("cgold", 1.2, .14, (0, 1.75, TW / 2 + .02), 18, rx=90); g.box("cdark", (.12, .8, .08), (0, 2.05, TW / 2 + .2)); g.box("cdark", (.55, .12, .08), (.22, 1.75, TW / 2 + .2))
    g.at(); g.box("ctrim", (TW + 1, .45, TW + 1), (0, 3.2, 0), ch=.12); rng = random.Random(3)
    for k in range(6):
        t = k / 6; w = (TW + 1.3) * (1 - t); g.box(("croofd", "croofe")[k % 2], (w, .85, w), (0, 3.8 + k * .7, 0), ch=.22)
    g.cyl("cwhite", .08, 2.4, (0, 8.6, 0), 5); g.box("cred", (1.4, .8, .07), (.75, 9.3, 0)); g.blob("cgold", .22, (0, 9.9, 0)); g.build(root)


if __name__ == "__main__":
    which = sys.argv[1:] or ["city", "tower_base", "tower_mid", "tower_top"]
    for nm in which:
        r6.reset(); root = r6.empty(nm); globals()[nm](root); p = os.path.join(OUT, nm + ".glb"); r6.export(p); print(nm, os.path.getsize(p) // 1024, "KB")
