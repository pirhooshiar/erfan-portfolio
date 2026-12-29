"""Roblox-shop hair: many thin overlapping pieces with pointed ends that flick out, matte, soft strands painted along them (vertex colours). Replaces the fluffy hair of a finished rig.
apply(r, style, tip=None): styles shag (Milo), long (Skye), curtain (Dustin). tip = colour of the streaks / the ends."""
import math, random
import bpy
from mathutils import Vector as V
import cast
def apply(r, style, tip=None, cols=None):
    H = [V(cast.lin(c)[:3]) for c in (cols or cast.CAST[r.who]["hair"][:3])]; TP = V(cast.lin(tip)[:3]) if tip else None; HC = cast.HC; PV = (0, 0, 4.97); g = random.Random(7); K = 14; VS, FS, CO = [], [], []
    P = lambda az, el, s: HC + V((0, .02, .04)) + V(cast.sup(math.radians(az), el, .6, .85)) * s
    def lock(pts, w, th=.07, streak=0.0, N=14, shade=0.0, tips=0.0, sharp=1.5):
        """a thin piece along a bezier: rounded outside, flat inside, a pointed end; streak = how much tip colour all over, tips = tip colour that fades in towards the end"""
        q = cast.bez(pts, N); b0 = len(VS); ph = g.uniform(0, 9); tone = g.uniform(-.2, .16) + shade; st = [g.uniform(-1, 1) for _ in range(K)]
        for i, p in enumerate(q):
            u = i / N; t = (q[min(i + 1, N)] - q[max(i - 1, 0)]).normalized(); n = p - HC; n.z *= .6; n = n - t * n.dot(t); n = n.normalized() if n.length > 1e-4 else V((0, -1, 0)); s = t.cross(n).normalized(); k = (.8 + .5 * min(u, .4)) * (1 if u < .42 else max(.015, 1 - ((u - .42) / .58) ** sharp))
            for j in range(K):
                a = 2 * math.pi * j / K; ca, sa = math.cos(a), math.sin(a); VS.append(p + s * (w / 2 * k * ca) + n * (th * (.3 + .7 * k) * (sa if sa > 0 else sa * .3)))
                li = .30 + .55 * math.sin(math.pi * min(1, .12 + u * .95)) + .34 * st[j] + tone - .30 * abs(ca) ** 3 - (.35 if sa < -.2 else 0); li = max(0, min(1, li)); c = H[0].lerp(H[1], min(1, li * 2)) if li < .5 else H[1].lerp(H[2], li * 2 - 1)
                if TP: f = max(streak, tips * max(0, min(1, (u - .52) / .4))); c = c.lerp(TP * (.55 + .6 * li), f)
                CO.append((*c, 1))
        for i in range(N): FS.extend((b0 + i * K + j, b0 + i * K + (j + 1) % K, b0 + (i + 1) * K + (j + 1) % K, b0 + (i + 1) * K + j) for j in range(K))
        FS.append(tuple(b0 + j for j in range(K - 1, -1, -1))); FS.append(tuple(b0 + N * K + j for j in range(K)))
    def row(azs, e0, el, w, lift, end, flick=.08, dz=0.0, a0=lambda a: a, jit=.06, th=.07, tips=0.0, streaks=(), shade=0.0):  # one layer of hair falling from the crown
        for i, a in enumerate(azs):
            e = el + g.uniform(-jit, jit); L = lift + g.uniform(-.02, .03); s = 1 if g.random() < .5 else -1; p1 = P(a, e + .30, L); p2 = P(a, e, end); o = V((p2.x, p2.y - HC.y, 0)).normalized()
            lock([P(a0(a), e0, L - .06), P(a0(a) * .5 + a * .5, min(e0 - .05, e + .85), L + .06), p1, p2 + o * flick * .2 + V((0, 0, dz * .7)), p2 + o * flick + V((-o.y, o.x, 0)) * (.05 * s) + V((0, 0, dz))], w * g.uniform(.88, 1.12), th, streak=1.0 if i in streaks else 0, tips=tips, shade=shade)
    def cap(front, side, back, s=1.10):  # a plain dark cap under everything
        n, rows = 40, 14; b0 = len(VS); vs = [P(360 * i / n, -.55 + (math.pi / 2 + .55) * j / rows, s) for j in range(rows + 1) for i in range(n)]; fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)]; av = lambda f, a: sum(vs[q][a] for q in f) / 4
        VS.extend(vs); CO.extend([(*(H[0] * .8), 1)] * len(vs)); FS.extend(tuple(b0 + q for q in f) for f in fs if not (av(f, 1) < HC.y - .2 and av(f, 2) < HC.z + front) and av(f, 2) > HC.z + (side if av(f, 1) < HC.y + .2 else back))
    R_ = lambda a, b, s: list(range(a, b + 1, s))
    if style == "shag":  # Milo: a shaggy wavy boy cut, off-centre part, the ends flick out
        cap(.62, .02, -.42); row(R_(88, 272, 14), 1.2, -.52, .36, 1.17, 1.13, .13, -.07); row(R_(80, 280, 13), 1.25, -.20, .36, 1.27, 1.26, .20, -.01, jit=.12); row(R_(76, 284, 15), 1.3, .12, .38, 1.36, 1.38, .22, .02, jit=.14, streaks=(2, 9) if tip else ()); row(R_(82, 278, 24), 1.36, .5, .38, 1.42, 1.45, .2, .06, jit=.12)
        for s in (-1, 1): row([s * 74, s * 84], 1.2, -.22, .30, 1.2, 1.15, .10, -.04); row([s * 66, s * 78], 1.25, .02, .32, 1.27, 1.21, .13, 0)
        pt = 22  # where the hair parts
        for i, (a, e, w, L, k) in enumerate(((64, .02, .30, 1.24, 0), (52, .10, .32, 1.28, 0), (40, .20, .32, 1.32, 0), (30, .30, .28, 1.33, 1), (8, .24, .32, 1.33, 0), (-6, .16, .34, 1.32, 0), (-20, .12, .34, 1.30, 1), (-34, .10, .34, 1.28, 0), (-48, .04, .34, 1.26, 0), (-62, -.04, .32, 1.24, 0))):
            d = 1 if a > pt else -1; e_ = P(a, e, 1.20); lock([P(pt + d * 5, 1.3, 1.16), P(pt + d * 16, 1.05, L + .16), P(a - d * 8, e + .5, L + .08), P(a, e + .16, L - .02), e_ + V((d * .10, -.05, -.02))], w, .08, streak=k if tip else 0)
        for i, (a, e, w, k) in enumerate(((58, .46, .38, 0), (36, .60, .36, 0), (4, .56, .38, 0), (-20, .50, .40, 0), (-44, .42, .40, 0))): d = 1 if a > pt else -1; lock([P(pt + d * 4, 1.38, 1.17), P(pt + d * 14, 1.15, L + .24), P(a, e + .35, L + .14), P(a + d * 6, e, L + .06) + V((d * .08, -.02, .02))], w, .08, streak=k)
        for a, d in ((200, (-.22, .12, .16)), (150, (.24, .12, .12)), (20, (.16, -.12, .14)), (180, (.05, .26, .14)), (330, (-.26, -.06, .12)), (100, (.32, .02, .04)), (260, (-.32, .04, .05))): b = P(a, 1.36, 1.2); lock([b, b + V(d) * .5 + V((0, 0, .08)), b + V(d) * 1.2 + V((0, 0, -.03))], .13, .035)  # loose strands on top
    if style == "long":  # Skye: long hair down the back, curtain bangs, the ends turn into her water blue
        cap(.64, -.05, -.5); azs = R_(100, 260, 13)
        for lay, (L, zend, w) in enumerate(((1.15, 3.05, .40), (1.23, 3.25, .42), (1.30, 3.6, .44))):
            for a in [x + 6 * lay for x in azs][:len(azs) - lay // 2]:
                p = P(a, -.35, L); o = V((p.x, p.y, 0)).normalized(); wv = .06 * (1 if g.random() < .5 else -1); z = zend + g.uniform(-.10, .10); lock([P(a, 1.25, L - .04), P(a, .75, L + .06), P(a, .1, L + .03), p + V((wv, .05, 0)), V((p.x * 1.04 - wv, max(p.y, .52) + .12, (4.2 + z) / 2)), V((p.x * 1.1, max(p.y, .52) + .16 + .04 * lay, z)) + o * .05], w, .075, N=20, tips=.95, sharp=2.2)
        for s in (-1, 1):
            for a, z, L, w in ((86, 3.78, 1.17, .30), (76, 3.92, 1.20, .28)): p = P(s * a, -.2, L); lock([P(s * a, 1.2, L), P(s * a, .7, L + .09), P(s * a, .15, L + .05), p, V((p.x + s * .04, p.y - .06, z + .2)), V((p.x + s * .10, p.y - .12, z))], w, .075, N=18, tips=.95, sharp=2.0)
            for a, e, L, w in ((72, -.04, 1.25, .30), (58, .08, 1.28, .32), (44, .18, 1.31, .32), (30, .28, 1.32, .30), (16, .38, 1.32, .26)): lock([P(s * 4, 1.3, 1.16), P(s * a * .5, 1.05, L + .15), P(s * (a - 6), e + .45, L + .06), P(s * a, e + .12, L - .03), P(s * (a + 7), e, 1.20) + V((s * .07, -.05, .0))], w, .075)
            lock([P(s * 5, 1.4, 1.17), P(s * 40, 1.1, 1.42), P(s * 78, .6, 1.38), P(s * 90, .1, 1.27)], .44, .08)
    if style == "curtain":  # Dustin: middle part, two soft wings that curl away from the face
        cap(.74, .02, -.42); row(R_(90, 270, 14), 1.2, -.50, .38, 1.17, 1.13, .10, -.05); row(R_(84, 276, 18), 1.25, -.12, .42, 1.26, 1.24, .10, -.02); row(R_(80, 280, 22), 1.3, .24, .46, 1.34, 1.33, .08, -.02)
        for s in (-1, 1):
            row([s * 76, s * 86], 1.2, -.20, .32, 1.22, 1.17, .10, -.03)
            for a, e, L, w in ((78, -.10, 1.28, .34), (68, .0, 1.33, .36), (58, .10, 1.38, .36), (48, .20, 1.42, .34), (38, .30, 1.44, .32)): lock([P(s * 3, 1.32, 1.16), P(s * a * .42, 1.12, L + .20), P(s * a * .86, e + .62, L + .14), P(s * (a + 4), e + .16, L + .02), P(s * (a + 12), e, 1.26) + V((s * .13, -.04, .04))], w, .09, sharp=1.8)
            lock([P(s * 4, 1.42, 1.18), P(s * 30, 1.25, 1.50), P(s * 70, .85, 1.52), P(s * 88, .42, 1.40) + V((s * .05, 0, 0))], .44, .09)
    if style == "fluffy":  # a round, full, fluffy cut: soft pieces fall from the crown on every side, a full fringe to the brows
        cap(.55, .02, -.40); row(R_(86, 274, 13), 1.2, -.46, .38, 1.20, 1.15, .06, -.05); row(R_(78, 282, 13), 1.28, -.08, .40, 1.32, 1.27, .08, -.03, jit=.09); row(R_(74, 286, 17), 1.44, .22, .42, 1.40, 1.36, .13, -.02, jit=.16)
        for s in (-1, 1): row([s * 74, s * 85], 1.2, -.16, .32, 1.24, 1.18, .06, -.04)
        row(R_(-66, 66, 11), 1.32, .13, .32, 1.27, 1.21, .04, -.02, a0=lambda a: a * .5 + 14, jit=.05, streaks=(3, 8) if tip else ()); row(R_(-72, 72, 14), 1.46, .28, .36, 1.34, 1.28, .07, -.01, a0=lambda a: a * .5 + 20, jit=.10, streaks=(7,) if tip else ()); [lock([P(q, 1.4, 1.2), P(q, 1.2, 1.36), P(q + 14, .9, 1.46), P(q + 26, .62, 1.46)], .30, .07) for q in R_(-160, 180, 38)]
    if style == "swept":  # swept up and over to one side: a high quiff in front, spiky ends
        cap(.66, .02, -.40); row(R_(88, 272, 13), 1.2, -.44, .36, 1.16, 1.12, .06, -.05); row(R_(84, 276, 15), 1.28, -.04, .40, 1.24, 1.21, .08, -.02)
        for s in (-1, 1): row([s * 72, s * 82], 1.1, -.10, .30, 1.17, 1.13, .04, -.03)
        for lay in (0, 1):  # spiky pieces from the hairline: up, then over to one side, every tip on its own
            for i, a in enumerate(R_(-66 + 8 * lay, 64, 13)):
                b = P(a, .56 + .24 * lay, 1.08); h = .26 + .10 * lay + g.uniform(-.05, .10); x = -.18 - .10 * lay + g.uniform(-.10, .06); lock([b, b + V((.05, -.16, .10)), b + V((x * .3, -.16, h)), b + V((x, -.04, h + .12)), b + V((x * 1.9, .06, h + .10 + g.uniform(-.06, .12)))], .30, .09, streak=1.0 if tip and (lay, i) in ((0, 3), (1, 6)) else 0, sharp=1.35)
        for i, a in enumerate(R_(-140, 200, 26)): b = P(a, .98 + .2 * (i % 2), 1.12); d = V((b.x - .1, b.y - HC.y + .1, 0)); lock([b, b + d * .10 + V((-.04, 0, .16)), b + d * .28 + V((-.12, .03, .28)), b + d * .5 + V((-.24, .08, .32 + g.uniform(-.06, .08)))], .34, .09, streak=1.0 if tip and i == 9 else 0, sharp=1.35)
    def bangs(e=.16): row(R_(-62, 62, 10), 1.3, e, .30, 1.25, 1.19, .02, -.01, a0=lambda a: a * .55, jit=.02); row([-70, 70], 1.25, -.02, .28, 1.25, 1.19, .02, -.02); row(R_(-54, 54, 18), 1.4, .50, .38, 1.33, 1.27, .03, 0, a0=lambda a: a * .4, jit=.04)
    def tail(b, d, w=.40, n=6, L=1.0):  # a bunch of hair that leaves the head at b, arcs out along d and falls
        d = V(d); u = V((-d.y, d.x, 0)).normalized() if abs(d.x) + abs(d.y) > .01 else V((1, 0, 0))
        for i in range(n): k = (i - (n - 1) / 2) / n; lock([b + u * k * .2, b + d * .5 + u * k * .5 + V((0, 0, .34)), b + d * 1.15 + u * k * .8 + V((0, 0, .1)), b + d * 1.2 + u * k * .9 + V((0, 0, -.65 * L)), b + d * (.95 + .12 * (i % 2)) + u * k * 1.1 + V((0, 0, (-1.25 - .14 * (i % 3)) * L))], w, .12, N=20, tips=.95, sharp=2.3)
        lock([b + u * -.17, b + d * .06 + V((0, 0, .15)), b + u * .17], .17, .1, streak=1.0, sharp=9); lock([b + u * -.17, b + d * .06 + V((0, 0, -.13)), b + u * .17], .17, .1, streak=1.0, sharp=9)
    if style == "hightail":  # full bangs, side pieces, a high ponytail
        cap(.55, -.05, -.42); [lock([P(a, -.44, 1.10), P(a, .0, 1.17), P(a, .6, 1.21), P(180, 1.1, 1.16)], .42, .09, sharp=6) for a in R_(96, 264, 12)]; row(R_(-90, 270, 30), 1.4, .75, .46, 1.22, 1.2, .0, 0); bangs()
        for s in (-1, 1): lock([P(s * 70, 1.0, 1.18), P(s * 80, .5, 1.27), P(s * 80, -.1, 1.2), P(s * 76, -.5, 1.18), P(s * 74, -.75, 1.2) + V((0, 0, -.14))], .28, .08, tips=.9, sharp=2.2)
        tail(P(180, .98, 1.16), (0, .62, 0))
    if style == "pigtails":  # full bangs and two high pigtails
        cap(.55, -.05, -.42); [lock([P(a, -.44, 1.10), P(a, .0, 1.17), P(a, .6, 1.21), P(100 if a < 180 else 260, 1.0, 1.16)], .42, .09, sharp=6) for a in R_(96, 264, 12)]; row(R_(-90, 270, 30), 1.4, .75, .46, 1.22, 1.2, .0, 0); bangs()
        for s in (-1, 1): lock([P(s * 70, 1.0, 1.18), P(s * 80, .5, 1.26), P(s * 80, -.1, 1.19), P(s * 76, -.5, 1.18)], .26, .08, tips=.9, sharp=2.2); tail(P(s * 98, .74, 1.17), (s * .56, .12, 0), .36, 6, .95)
    if style == "longbangs":  # long loose hair, full bangs, front pieces over the shoulders
        cap(.55, -.05, -.5)
        for lay, (L, zend, w) in enumerate(((1.15, 3.0, .40), (1.24, 3.3, .42), (1.32, 3.7, .42))):
            for a in R_(98 + 4 * lay, 262 - 4 * lay, 13): p = P(a, -.35, L); wv = .10 * (1 if g.random() < .5 else -1); z = zend + g.uniform(-.12, .12); y = max(p.y, .5); lock([P(a, 1.25, L - .04), P(a, .75, L + .08), P(a, .1, L + .05), V((p.x * 1.06 + wv, y + .10, 4.25)), V((p.x * 1.12 - wv, y + .16, (4.1 + z) / 2)), V((p.x * 1.2 + wv, y + .24, z))], w, .08, N=20, tips=.95, sharp=2.4)
        for s in (-1, 1):
            for a, z, L in ((84, 3.72, 1.18), (74, 3.86, 1.22)): p = P(s * a, -.2, L); lock([P(s * a, 1.2, L), P(s * a, .7, L + .1), P(s * a, .1, L + .06), p, V((p.x + s * .10, p.y - .10, z + .25)), V((p.x + s * .02, p.y - .16, z))], .32, .08, N=18, tips=.95, sharp=2.2)
        row(R_(-90, 270, 30), 1.42, .7, .48, 1.32, 1.31, .02, 0); bangs()
    me = bpy.data.meshes.new("rhair"); me.from_pydata([tuple(v) for v in VS], [], FS); m = cast.mat("rhair_" + r.who + style, vcol=True, rough=.78); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(FS)); ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", [x for c in CO for x in c])
    o = bpy.data.objects.new("rhair", me); cast.sc.collection.objects.link(o); o.visible_shadow = False; cast.hang(o, r.hairp, PV); r.objs.append(o); r.hair.hide_render = r.hair.hide_viewport = True; r.objs.remove(r.hair) if r.hair in r.objs else None; r.cap.hide_render = True; r.hair = o
