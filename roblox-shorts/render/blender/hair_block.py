"""Classic block hair (one chunky shell plus a few big wedges) that replaces the fluffy hair of a finished rig. styles: cut, flat, bob, spike"""
import math
import bpy
from mathutils import Vector as V
import cast
rad = math.radians
def blocky(r, style):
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
