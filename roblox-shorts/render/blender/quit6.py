"""One Day Off, "stuck in your phone" (he escapes into a real kitchen). World: quit_world.py + the phone; shots: quit6_shots.py. The kitchen itself is a generated clip, cut in by assemble_phone.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math, quit_world, villain_world as VW, film as F
from film import M, box, cyl, mesh, link, text
from quit6_words import WT, BEEPS
VW.WT = WT; VW.BP6 = BEEPS; VW.S = quit_world.S; VW.VWF = VW.__file__; X = VW.X; _b = VW.build_props
def build_props():
    _b()
    def col(n): F.CUR[0] = n; e = F.empty(n, (0, 0, -60)); link(e); X[n] = e; return e
    import random; g = random.Random(4); w = M("#f4fbff", emit=1.1, fogon=False)
    for n, arms, L in (("crack1", 7, 1.5), ("crack2", 15, 5.4)):  # broken glass: rays from one point, with a few cross lines
        e = col(n)
        for i in range(arms):
            a = 2 * math.pi * i / arms + g.uniform(-.2, .2); p = (0, 0); pts = [p]
            for j in range(4): a += g.uniform(-.35, .35); p = (p[0] + L / 4 * math.cos(a), p[1] + L / 4 * math.sin(a)); pts.append(p)
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]): cyl((x0, 0, z0), (x1, 0, z1), .022, .018, w, 5, e)
            if i % 2: b = a + .5; cyl((pts[2][0], 0, pts[2][1]), (pts[2][0] + .5 * L / 4 * math.cos(b + 1.4), 0, pts[2][1] + .5 * L / 4 * math.sin(b + 1.4)), .018, .014, w, 5, e)
    for n in ("thumb", "finger"):  # a giant finger: the tip is at 0, it points up (+z); the nail looks at the viewer (-y)
        e = col(n); s = M("#e8b08c", rough=.6, var=.03); r = 1.55 if n == "thumb" else 1.2; o = VW._sphere((0, 0, -r * 1.05), (r, r * .8, r * 1.15), s, 32); link(o); o.parent = e; c = cyl((0, 0, -r), (.1, 0, -14), r, r * 1.12, s, 32, e); c.scale = (1, .8, 1)
        o = VW._sphere((0, -r * .55, -r * .95), (r * .66, r * .32, r * .78), M("#f7d2c0", rough=.3), 28); link(o); o.parent = e
    e = col("kwall")  # the fake kitchen: a painted wall, low enough that Carl shows over the top
    box((0, 0, 3.5), (17, .2, 7.0), M("#fbeccb"), parent=e); [box((0, -.12, z), (17, .02, .07), M("#e6d2a4"), parent=e) for z in (4.1, 4.9, 5.7, 6.5)]; [box((x * 1.3, -.12, 5.1), (.07, .02, 3.6), M("#e6d2a4"), parent=e) for x in range(-6, 7)]
    box((0, -.45, 1.5), (17, .8, 3.0), M("#c98548", var=.06), parent=e); box((0, -.6, 3.1), (17.2, 1.2, .24), M("#8a5228", var=.06), parent=e); [box((x, -.88, 1.5), (2.6, .06, 2.3), M("#dda066"), parent=e, bevel=.05) for x in (-6, -3, 0, 3, 6)]
    box((-4.6, -.16, 5.4), (3.0, .1, 2.4), M("#ffffff"), parent=e); box((-4.6, -.24, 5.4), (2.6, .06, 2.0), M("#7fd0ff", emit=.5), parent=e); box((-4.6, -.29, 5.4), (.12, .06, 2.0), M("#ffffff"), parent=e)
    cyl((-2.6, -.6, 3.2), (-2.6, -.6, 4.5), .5, .55, M("#ff5a4a"), 20, e); cyl((3.4, -.6, 3.2), (3.4, -.6, 3.8), .5, 1.0, M("#38b8c8"), 24, e)
    for x, z, c in ((2.95, 4.0, "#ff9a1f"), (3.5, 4.15, "#e23a3a"), (3.95, 4.0, "#ffd23a")): o = VW._sphere((x, -.6, z), (.42, .42, .42), M(c), 16); link(o); o.parent = e
    e = col("foam"); bn = M("#e8a24a", var=.05); fm = M("#fbfbf4", rough=.95)  # the foam burger: a bite is missing on the right and it is white foam inside
    for z0, z1, r0, r1, c in ((0, .34, 1.12, 1.2, bn), (.34, .62, 1.24, 1.24, M("#6b3a22", var=.08)), (.62, .7, 1.32, 1.26, M("#ffc21f")), (.7, .84, 1.2, 1.2, M("#ff4a34")), (.84, .98, 1.4, 1.3, M("#6ed34a", var=.06)), (.98, 1.3, 1.22, 1.1, bn), (1.3, 1.52, 1.1, .8, bn), (1.52, 1.64, .8, .3, bn)): cyl((0, 0, z0), (0, 0, z1), r0, r1, c, 30, e)
    for i in range(11): o = VW._sphere((.75 * math.cos(i * 2.4) * (.3 + .07 * i), .75 * math.sin(i * 2.4) * (.3 + .07 * i), 1.6 - .02 * i), (.07, .05, .04), M("#fff2cc"), 8); link(o); o.parent = e
    for i, (x, z) in enumerate(((.95, .3), (1.05, .75), (.95, 1.2), (.7, .95), (.7, .5))): o = VW._sphere((x, -.85, z), (.34, .34, .34), fm, 14); link(o); o.parent = e
    q = text("FOAM", (-.5, -1.42, .3), .34, M("#ffffff", emit=.6), (90, 0, 0), ext=.02); q.parent = e
    F.CUR[0] = None
VW.build_props = build_props
VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "quit6_shots.py"), END=51.48, out="out/quit6")
