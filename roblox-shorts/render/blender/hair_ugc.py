"""Big layered Roblox-avatar-shop style hair: hundreds of thin flat ribbons with fine strand lines (vertex colours), a smooth parting, S-curved ends that flick up, loose flyaways. Our own shapes.
apply(r, style, tip=None, cols=None): messy (Milo), wavy (Dustin), layers (Skye). tip = colour of a few streaks (boys) or of the ends (layers)."""
import math, random, os, pickle, hashlib
SRC = open(__file__).read()
import bpy
from mathutils import Vector as V
import cast
def bern(pts, n): m = len(pts) - 1; return [sum((pts[i] * (math.comb(m, i) * u ** i * (1 - u) ** (m - i)) for i in range(m + 1)), V()) for u in (k / n for k in range(n + 1))]
def apply(r, style, tip=None, cols=None):
    H = [V(cast.lin(c)[:3]) for c in (cols or cast.CAST[r.who]["hair"][:3])]; TP = V(cast.lin(tip)[:3]) if tip else None; HC = cast.HC; g = random.Random(11); U = g.uniform; VS, FS, CO = [], [], []
    P = lambda az, el, s: HC + V((0, .02, .04)) + V(cast.sup(math.radians(az), el, .7, .85)) * s
    def lock(pts, w, th=.035, streak=0.0, tips=0.0, N=18, K=9, shade=0.0, taper=.5, sharp=1.25):
        N = max(8, round(N * .72)); q = bern(pts, N); s0 = None; B = 2 if K > 3 else 1; b0 = len(VS); tone = U(-.13, .13) + shade; st = [U(-1, 1) for _ in range(K)]; sh = U(.2, .4)
        for i, p in enumerate(q):
            u = i / N; t = (q[min(i + 1, N)] - q[max(i - 1, 0)]).normalized(); n = p - HC; n.z *= .7; n = n - t * n.dot(t); n = n.normalized() if n.length > 1e-4 else V((0, -1, 0)); s = t.cross(n).normalized(); s = s if s0 is None else (s * .35 + s0 * .65 if s.dot(s0) > 0 else s0); s = (s - t * s.dot(t)).normalized(); s0 = s; n = s.cross(t).normalized(); k = (.75 + .25 * min(1, u / .3)) * (1 if u < taper else max(.0, 1 - ((u - taper) / (1 - taper)) ** sharp))
            for side, m_ in ((1, K), (-1, B)):
                for j in range(m_):
                    x = 2 * j / (K - 1) - 1 if side > 0 else (.55 * (2 * j - 1) if B == 2 else 0); VS.append(p + s * (w / 2 * k * x) + n * (min(1, k * 1.6) * th * (1 - x * x) * (1 if side > 0 else -.2) + (.10 * w * k * (1 - x * x) if side > 0 else 0)))
                    li = .26 + .36 * math.exp(-((u - sh) / .2) ** 2) + .16 * u + .26 * st[j] + tone - .16 * abs(x) ** 4 - (.3 if side < 0 else 0); li = max(0, min(1, li)); c = H[0].lerp(H[1], li * 2) if li < .5 else H[1].lerp(H[2], li * 2 - 1)
                    if TP: c = c.lerp(TP * (.35 + .9 * li), max(streak * min(1, u * 4), tips * max(0, min(1, (u - .5) / .42))))
                    CO.append((*c, 1))
        M = K + B; ring = list(range(K)) + list(range(M - 1, K - 1, -1))
        for i in range(N):
            for j in range(M): a, b = ring[j], ring[(j + 1) % M]; FS.append((b0 + i * M + a, b0 + i * M + b, b0 + (i + 1) * M + b, b0 + (i + 1) * M + a))
    def out(p): o = V((p.x, p.y - HC.y, 0)); return o.normalized() if o.length > 1e-4 else V((0, 1, 0))
    def cap(front, side, back, s=1.09):
        n, rows = 40, 14; b0 = len(VS); vs = [P(360 * i / n, -.55 + (math.pi / 2 + .55) * j / rows, s) for j in range(rows + 1) for i in range(n)]; av = lambda f, a: sum(vs[q][a] for q in f) / 4
        VS.extend(vs); CO.extend([(*(H[0] * .7), 1)] * len(vs)); FS.extend(tuple(b0 + q for q in f) for f in [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)] if not (av(f, 1) < HC.y - .2 and av(f, 2) < HC.z + front) and av(f, 2) > HC.z + (side if av(f, 1) < HC.y + .2 else back))
    def flick(a, a0, e, L0, L1, w, reach, up, curl, **k):  # one S-curved piece: leaves the part at a0, swells over the head, the end flicks out and up
        p = P(a, e, L1); o = out(p); s = V((-o.y, o.x, 0)); lock([P(a0, 1.32, L0 - .06), P(a0 * .35 + a * .65, max(e + .75, .95), L0 + .16), P(a, e + .42, L0 + .10), p - o * .02, p + o * reach * .55 + s * curl * .3 + V((0, 0, -.16)), p + o * reach * 1.15 + s * curl + V((0, 0, up - .06)), p + o * reach * 1.6 + s * curl * 1.5 + V((0, 0, up + .02))], w, **k)
    def shell(pt, n, e, L0, L1, w, reach, up, a_lo, je=.08, streaks=(), **k):  # one layer of them all round, split at the part
        for i in range(n): a = pt + a_lo + (360 - 2 * a_lo) * (i + U(.2, .8)) / n; d = 1 if a - pt < 180 else -1; flick(a, pt + d * U(8, 60) + (0 if abs(a - pt - 180) > 70 else d * 60), e + U(-je, je), L0 + U(-.03, .04), L1 + U(-.03, .03), w * U(.75, 1.25), reach * U(.35, 1.0), up * U(.2, 1.6), U(-.16, .16), streak=1.0 if i in streaks else 0, **k)
    def fly(n, pt=0):  # thin loose hairs
        for _ in range(n): a = U(0, 360); b = P(a, U(.7, 1.3), 1.30); o = out(b); s = V((-o.y, o.x, 0)) * U(-.25, .25); L = U(.22, .5); lock([P(a, 1.35, 1.2), b + V((0, 0, .06)), b + o * L * .5 + s * .4 + V((0, 0, U(.12, .3)))  , b + o * L + s + V((0, 0, U(-.14, .06)))], U(.025, .05), .012, K=3, N=14)
    def lobe(pt, d, spread, e, L, w, n, drop=.0, **k):  # the big smooth waves on both sides of the part
        for i in range(n): f = i / max(1, n - 1); a = pt + d * (8 + spread * f); lock([P(pt + d * 2, 1.40 - .1 * f, 1.10), P(pt + d * (10 + 14 * f), 1.22, L + .20), P(pt + d * (16 + spread * f * .7), .92, L + .19), P(a, e + .36 + .10 * f, L + .05), P(a + d * 5, e + .10 * f, L - .08), P(a + d * (13 + U(0, 9)), e - .07 - drop, L - .07) + V((d * .07, -.02, .03))], w * U(.85, 1.15), **k)
    KEY = os.path.join(os.environ.get("CAST_TEX", "/tmp"), "ugc_" + hashlib.md5(repr((style, tip, [tuple(h) for h in H], SRC)).encode()).hexdigest()[:16] + ".pkl"); hit = os.path.exists(KEY)
    if hit: VS, FS, CO = pickle.load(open(KEY, "rb"))
    if style in ("messy", "wavy") and not hit:
        mid = style == "wavy"; pt = 0 if mid else 16
        cap(.62, .0, -.44)
        shell(pt, 34, -.50, 1.14, 1.12, .24, .10, .00, 92, streaks=()); shell(pt, 36, -.26, 1.19, 1.20, .25, .20, .06, 86); shell(pt, 34, .02, 1.25, 1.28, .26, .27, .09, 78, streaks=(5, 27) if tip else ()); shell(pt, 30, .32, 1.31, 1.34, .27, .30, .10, 66, je=.12); shell(pt, 22, .62, 1.33, 1.38, .28, .26, .08, 60, je=.12, streaks=(3,) if tip else ())
        for d in (-1, 1):  # sideburn pieces, then the fringe in three depths
            for a, e in ((86, -.30), (80, -.16), (74, -.02)): lock([P(pt + d * 20, 1.34, 1.14), P(d * 50, 1.05, 1.40), P(d * a, .55, 1.32), P(d * a, e + .2, 1.21), P(d * (a + 3), e - .12, 1.19), P(d * (a + 5), e - .34, 1.19)], .15, th=.02, sharp=1.8)
        for d in (-1, 1):
            R = (64 - pt * d); lobe(pt, d, R, .12 if not mid else .22, 1.20, .20, 9, shade=-.14); lobe(pt, d, R + 4, .22 if not mid else .34, 1.27, .23, 8); lobe(pt, d, R + 8, .42 if not mid else .5, 1.33, .27, 6, shade=.05, streak=0)
            if not mid: lobe(pt, d, R - 6, .15, 1.29, .10, 5, streak=1.0 if tip and d < 0 else 0)
        if not mid:
            for a0, a1, e in ((10, -4, .17), (20, 24, .20), (4, -18, .13), (24, 38, .16)): lock([P(a0, 1.35, 1.14), P(a0, 1.05, 1.42), P((a0 + a1) / 2, .6, 1.33), P(a1, e + .10, 1.24), P(a1 + (8 if a1 > pt else -8), e, 1.17)], .15)
        fly(26)
    if style == "layers" and not hit:
        cap(.66, -.05, -.5); pt = 6
        for lay, (n, L, zend, w, fl) in enumerate(((22, 1.12, 2.95, .30, .10), (22, 1.18, 3.10, .28, .16), (20, 1.24, 3.45, .27, .24), (16, 1.29, 3.9, .25, .28))):
            for i in range(n):
                a = 96 + 168 * (i + U(.2, .8)) / n; d = 1 if a < 180 else -1; p = P(a, -.3, L); y = max(p.y, .50) + .06 + .04 * lay; z = zend + U(-.13, .13); wv = U(-.07, .07); X = p.x * (1.08 + .05 * lay)
                lock([P(pt + d * U(10, 170), 1.38, L - .05), P(a, 1.02, L + .17), P(a, .3, L + .08), p + V((wv, .04, 0)), V((X - wv, y, (4.2 + z) / 2)), V((X * 1.03 + wv, y + .02, z + .22)), V((X * 1.08 + math.copysign(fl * .7, X), y + fl * .7, z + .08))], w * U(.8, 1.2), N=26, tips=.85, taper=.62, sharp=1.5)
        for lay in (0, 1): [lock([P(pt, 1.45, 1.14), P(a + U(-6, 6), 1.2, 1.36 + .03 * lay), P(a, .8, 1.38 + .03 * lay), P(a, .3, 1.35), P(a, -.25, 1.33), P(a + U(-5, 5), -.75 + U(-.2, .2), 1.36)], .30, shade=.03, taper=.35) for a in range(100 + 8 * lay, 266, 15)]
        for d in (-1, 1):
            for a, z, L, w in ((88, 3.35, 1.16, .24), (82, 3.5, 1.19, .22), (76, 3.75, 1.22, .18), (70, 3.98, 1.24, .13)):  # long pieces that frame the face
                p = P(d * a, -.2, L); lock([P(pt + d * 14, 1.34, L - .04), P(d * 48, 1.0, L + .17), P(d * a, .4, L + .10), p, V((p.x + d * .10, p.y - .10, z + .35)), V((p.x + d * .02, p.y - .16, z + .12)), V((p.x + d * .20, p.y - .20, z))], w, N=26, tips=.85, taper=.62, sharp=1.5)
            lobe(pt, d, 60 - pt * d, .20, 1.21, .20, 9, drop=.02); lobe(pt, d, 68 - pt * d, .34, 1.26, .24, 8, drop=.02); lobe(pt, d, 80 - pt * d, .52, 1.30, .28, 7, shade=.04)
            for a, e in ((66, -.12), (58, .0), (50, .08)): lock([P(pt + d * 6, 1.35, 1.14), P(d * 26, 1.1, 1.44), P(d * a * .86, .6, 1.38), P(d * a, e + .2, 1.27), P(d * (a + 8), e, 1.21)], .13)
        fly(18)
    if not hit: VS = [tuple(v) for v in VS]; pickle.dump((VS, FS, CO), open(KEY + str(os.getpid()), "wb")); os.replace(KEY + str(os.getpid()), KEY)
    me = bpy.data.meshes.new("uhair"); me.from_pydata([tuple(v) for v in VS], [], FS); m = cast.mat("uhair_" + r.who + style, vcol=True, rough=.7); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", [x for c in CO for x in c])
    o = bpy.data.objects.new("uhair", me); cast.sc.collection.objects.link(o); cast.hang(o, r.hairp, (0, 0, 4.97)); r.objs.append(o); r.hair.hide_render = r.hair.hide_viewport = True; r.objs.remove(r.hair) if r.hair in r.objs else None; r.cap.hide_render = True; r.objs.remove(r.cap) if r.cap in r.objs else None; o.visible_shadow = False; r.hair = o
