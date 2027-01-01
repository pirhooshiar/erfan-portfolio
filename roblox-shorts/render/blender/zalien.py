"""Zorb and his mom as real cartoon aliens (not block people): one big eye with lids, a wide mouth with teeth and drool, tentacle arms and legs, rubbery skin. They hang on the same joints as the block rig, so every pose, prop and camera of the film still fits."""
import math, bpy, bmesh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import cast, film as F, villain_world as VW
C, SN, PI, rad = math.cos, math.sin, math.pi, math.radians
LOOKS = dict(zorb=dict(skin="#6fb83e", dark="#3f8a3a", spot="#2f6f3a", belly="#c4e690", lip="#3f8a3a", iris="#e8582a"), zmom=dict(skin="#8f6cc0", dark="#6a4a9c", spot="#4a9c98", belly="#d8b8e0", lip="#d23a5e", iris="#3a8ad8"))
def spline(P, n):  # a smooth line through points, with a radius on each
    P = [tuple(p) for p in P]; Q = [tuple(2 * a - b for a, b in zip(P[0], P[1]))] + P + [tuple(2 * a - b for a, b in zip(P[-1], P[-2]))]; out = []
    for i in range(len(P) - 1):
        for k in range(n): t = k / n; out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*Q[i:i + 4])))
    return out + [P[-1]]
def sweep(name, P, m, n=10, k=20, closed=False):  # points (x, y, z, radius)
    c = spline(P, n) if not closed else P; N = len(c); vs = []; u = None; fs = []
    for i in range(N):
        p = V(c[i][:3]); d = (V(c[(i + 1) % N if closed else min(N - 1, i + 1)][:3]) - V(c[i - 1 if closed else max(0, i - 1)][:3])).normalized(); u = (u - d * u.dot(d)).normalized() if u else (V((0, 1, 0)) - d * d.y).normalized() if abs(d.y) < .95 else d.orthogonal().normalized(); w = d.cross(u); vs += [p + (u * C(2 * PI * j / k) + w * SN(2 * PI * j / k)) * c[i][3] for j in range(k)]
    for i in range(N if closed else N - 1):
        for j in range(k): a, b = i, (i + 1) % N; fs.append((a * k + j, a * k + (j + 1) % k, b * k + (j + 1) % k, b * k + j))
    if not closed: vs += [V(c[0][:3]), V(c[-1][:3])]; fs += [(len(vs) - 2, (j + 1) % k, j) for j in range(k)] + [(len(vs) - 1, (N - 1) * k + j, (N - 1) * k + (j + 1) % k) for j in range(k)]
    return cast.obj(name, vs, fs, [m], smooth=True)
def skinmat(n, L):  # rubbery: soft patches, darker spots, fine bumps
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; A = t.nodes.new; b = t.nodes["Principled BSDF"]; lk = t.links.new; tc = A("ShaderNodeTexCoord"); no = A("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.6; lk(tc.outputs["Object"], no.inputs["Vector"])
    r = A("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .66; r.color_ramp.elements[0].color = cast.lin(L["dark"]); r.color_ramp.elements[1].color = cast.lin(L["skin"]); lk(no.outputs[0], r.inputs[0])
    n2 = A("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 9; bu = A("ShaderNodeBump"); bu.inputs["Strength"].default_value = .12; bu.inputs["Distance"].default_value = .05; lk(tc.outputs["Object"], n2.inputs["Vector"]); lk(n2.outputs[0], bu.inputs["Height"]); lk(bu.outputs[0], b.inputs["Normal"])
    lk(r.outputs[0], b.inputs["Base Color"]); lk(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .06; b.inputs["Roughness"].default_value = .38; return m
def fuse(name, balls, m, vox=.055, it=10):  # many balls melted into one soft body
    bm = bmesh.new()
    for c, s in balls:
        o = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1)["verts"]
        for v in o: v.co = V((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); VW.sc.collection.objects.link(o); q = o.modifiers.new("r", "REMESH"); q.mode = "VOXEL"; q.voxel_size = vox; q = o.modifiers.new("s", "SMOOTH"); q.factor = .6; q.iterations = it
    me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me2; me2.materials.clear(); me2.materials.append(m); me2.polygons.foreach_set("use_smooth", [True] * len(me2.polygons)); return o
EYE = V((0, -.50, 5.30)); ER = .56
# eye: upper lid (0 open, 1 shut), tilt, lower lid, pupil size, look x, look z
EYES = dict(evil=(.44, 0, .12, .17, 0, 0), laugh=(.30, 0, .34, .17, 0, 0), shout=(.14, 0, 0, .14, 0, 0), angry=(.42, 0, .10, .15, 0, 0), panic=(-.05, 0, 0, .09, 0, 0), happy=(.10, 0, .14, .24, 0, 0), hmm=(.40, 10, .10, .18, 22, 14), read=(.34, 0, .06, .18, 0, -22), sad=(.36, 0, .04, .22, 0, -10), neutral=(.40, 0, .08, .19, 0, 0))
# mouth: corner height, half width, top bow, bottom drop, teeth (top, bottom), tongue
MOUTH = dict(grin=(.16, .66, -.06, .34, 1, 1, 0), grin2=(.18, .68, -.04, .52, 1, 1, 1), laugh=(.20, .68, -.02, .66, 1, 0, 1), small=(.02, .44, .10, .30, 1, 0, 1), shout=(-.02, .56, .18, .62, 1, 1, 1), shout2=(0, .50, .14, .42, 1, 1, 1), frown=(-.16, .58, .10, .16, 1, 1, 0), frown2=(-.14, .54, .12, .36, 1, 1, 0), smirk=(.08, .52, -.02, .035, 1, 0, 0), sad=(-.17, .50, .08, .0, 0, 0, 0), sadt=(-.20, .50, .14, .20, 1, 0, 0))
FACE = {"evil": ("evil", "grin"), "evil+t": ("evil", "grin2"), "laugh": ("laugh", "laugh"), "laugh+t": ("laugh", "grin2"), "shout": ("shout", "shout"), "shout+t": ("shout", "shout2"), "angry": ("angry", "frown"), "angry+t": ("angry", "frown2"), "panic": ("panic", "shout"), "panic+t": ("panic", "shout2"), "happy": ("happy", "grin2"), "happy+t": ("happy", "laugh"), "hmm": ("hmm", "smirk"), "hmm+t": ("hmm", "small"), "read": ("read", "smirk"), "sad": ("sad", "sad"), "sad+t": ("sad", "sadt"), "neutral": ("neutral", "smirk")}
def shell(name, r, a0, a1, m, th=.05):  # part of a ball, turned round the x axis: an eyelid
    vs = []; N, K = 40, 18
    for j in range(K + 1):
        a = rad(a0 + (a1 - a0) * j / K)
        for i in range(N + 1): u = -PI / 2 + PI * i / N; vs.append((r * SN(u), -r * C(u) * C(a), r * C(u) * SN(a)))
    o = cast.obj(name, vs, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(K) for i in range(N)], [m], smooth=True); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = th; s.offset = 1; return o
def build(r):
    L = LOOKS[r.who]; mom = r.who == "zmom"; w = r.who; new = []; B, NK = (0, 0, 2), (0, 0, 4.02); sk = skinmat(w + "_rub", L); mt = lambda n, c, **k: cast.mat(w + "_" + n, c, **k); sph = VW._sphere
    for o in r.objs: o.hide_render = o.hide_viewport = True
    r.objs = []; r.opt = {}; r.neck.scale = (1.30,) * 3
    def put(o, e, at): cast.hang(o, e, at); new.append(o); return o
    belly, spot, cup = mt("belly", L["belly"], rough=.45), mt("spot", L["spot"], rough=.4), mt("cup", L["belly"], rough=.5)
    body = put(fuse(w + "_body", [((0, .05, 2.05), (1.12, .92, .66)), ((0, .02, 2.7), (1.02, .84, .80)), ((0, .02, 3.3), (.86, .70, .70)), ((0, .04, 3.9), (.66, .58, .62)), ((-.86, .04, 3.52), (.42, .40, .40)), ((.86, .04, 3.52), (.42, .40, .40)), ((0, .04, 4.3), (.62, .56, .5))], sk), r.body, B)
    for z, s in ((3.22, .40), (2.86, .50), (2.48, .56), (2.10, .54)): put(sweep(w + "_fold", [(s * 1.05 * SN(rad(a)), .03 - (.76 if z > 3 else .88) * C(rad(a)) * (1 if z > 2.3 else .98), z - .05 * C(rad(a)), .085 * max(.12, C(rad(a * 1.02)))) for a in range(-80, 81, 20)], belly, 6), r.body, B)
    # the head: a tall bulb with a heavy jaw, a brow, cheeks, little ear frills
    hb = [((0, .08, 5.42), (.74, .70, .74)), ((0, .06, 4.85), (.80, .70, .60)), ((0, -.02, 4.42), (.90, .74, .46)), ((0, .06, 4.05), (.64, .58, .46)), ((-.56, -.20, 4.52), (.36, .34, .30)), ((.56, -.20, 4.52), (.36, .34, .30)), ((0, -.34, 4.16), (.52, .36, .22)), ((0, -.14, 5.34), (.66, .56, .62))]
    head = put(fuse(w + "_head", hb, sk, .05, 9), r.neck, NK); bv = BVHTree.FromPolygons([head.matrix_world.to_translation() * 0 + v.co for v in head.data.vertices], [tuple(p.vertices) for p in head.data.polygons]); off = V(NK)
    def fy(x, z):  # the front of the face at (x, z)
        for dx in (0, .03, .08, .15):
            for q in (V((x * (1 - dx), -4, z)), V((x * (1 - dx), -4, z)) - off): 
                h = bv.ray_cast(q, V((0, 1, 0)))
                if h[0]: return h[0].y
        return -.4
    for q in (-1, 1):
        put(sweep(w + "_ear", [(q * .66, .10, 4.98, .15), (q * .92, .14, 5.16, .13), (q * 1.10, .18, 5.44, .07), (q * 1.16, .20, 5.66, .015)], sk), r.neck, NK)
        put(sweep(w + "_ear2", [(q * .68, .12, 4.80, .12), (q * .92, .18, 4.84, .09), (q * 1.10, .24, 4.98, .015)], sk), r.neck, NK)
    for x, z, s in ((-.34, 5.98, .12), (.14, 6.10, .15), (.46, 5.86, .10), (-.62, 5.62, .075), (.66, 5.56, .07)): put(sph((x, fy(x, z) + .0, z), (s, .045, s * .8), spot, 20), r.neck, NK)
    # ---- the eye
    e = cast.empty(w + "_eye", EYE - V(NK), r.neck); new.append(e); ew = mt("white", "#fbf6d8", rough=.12, glow=.10); put(sph(EYE, (ER,) * 3, ew, 48), r.neck, NK); iris = cast.empty(w + "_iris", (0, 0, 0), e); new.append(iris)
    def cap(name, a, lift, m):  # a round patch lying on the eyeball (a = half angle)
        vs = [(0, -ER * lift, 0)]; N, K = 40, 6
        for j in range(1, K + 1): vs += [(ER * lift * SN(a * j / K) * C(2 * PI * i / N), -ER * lift * C(a * j / K), ER * lift * SN(a * j / K) * SN(2 * PI * i / N)) for i in range(N)]
        o = cast.obj(name, vs, [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)] + [(1 + (j - 1) * N + i, 1 + j * N + i, 1 + j * N + (i + 1) % N, 1 + (j - 1) * N + (i + 1) % N) for j in range(1, K) for i in range(N)], [m], smooth=True); o.parent = iris; new.append(o); return o
    col, blk, sh = cap(w + "_col", 1, 1.006, mt("irisc", L["iris"], rough=.2, glow=.15)), cap(w + "_pup", 1, 1.012, mt("pup", "#0c0a10", rough=.1)), cap(w + "_shine", .1, 1.02, mt("shine", "#ffffff", rough=.1, glow=1.0)); sh.rotation_euler = (rad(-15), 0, rad(-13))
    up, lo = shell(w + "_lidU", ER * 1.05, 0, 180, sk), shell(w + "_lidL", ER * 1.04, -180, 0, sk)
    for o in (up, lo): o.parent = e; new.append(o)
    lash = []
    if mom:
        for a in (-52, -32, -11, 11, 32, 52): q = V((SN(rad(a)), -C(rad(a)), 0)) * ER * 1.08; o = sweep(w + "_lash", [(*q, .035), (*(q * 1.22 + V((0, 0, .06))), .028), (*(q * 1.38 + V((0, 0, .20))), .006)], mt("lash", "#1a1020", rough=.4), 5, 8); o.parent = up; new.append(o)
    # ---- one mouth per shape, lying on the face
    dark, tooth, tong, lip, dro = mt("in", "#3a0a22", rough=.5), mt("tooth", "#fff6dc", rough=.2, glow=.12), mt("tongue", "#d8508a", rough=.3, glow=.06), (mt("lip", L["lip"], rough=.3) if mom else sk), mt("drool", "#d8f6ff", rough=.04, glow=.35); MZ = 4.42; groups = {}
    for n, (cor, wd, tb, dr, tt, tb_, tg) in MOUTH.items():
        a0 = len(new); N = 44; top = lambda u: cor * u * u + tb * (1 - u * u); bot = lambda u: cor * u * u - max(dr, .012) * (1 - abs(u) ** 2.4) + min(0, tb) * (1 - u * u) + (tb * (1 - u * u) if dr < .05 and tb > 0 else 0); pt = lambda u, z, d: (u * wd, fy(u * wd, MZ + z) - d, MZ + z); us = [-1 + 2 * i / N for i in range(N + 1)]
        if dr > .03:
            K = 10; vs = [pt(u, bot(u) + (top(u) - bot(u)) * j / K, .012) for j in range(K + 1) for u in us]; put(cast.obj(w + "_in_" + n, vs, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(K) for i in range(N)], [dark], smooth=True), r.neck, NK)
            if tg: put(sph((.0, fy(0, MZ + bot(0) + .12) - .0, MZ + bot(0) + .09), (wd * .46, .06, .11), tong, 24), r.neck, NK)
            def teeth(u0, side, h, tw):
                z0 = top(u0) if side > 0 else bot(u0); h = min(h, (top(u0) - bot(u0)) * (.62 if not (tt and tb_) else .52)); 
                if h < .03: return
                q = [pt(u0 + d, z0 + side * .01, .03) for d in (-tw, tw)]; b_ = pt(u0 + .01, z0 - side * h, .05); m0 = pt(u0, z0 - side * h * .25, .11); put(cast.obj(w + "_t", [q[0], q[1], b_, m0], [(0, 1, 3), (1, 2, 3), (2, 0, 3)][:: 1], [tooth], bevel=.012), r.neck, NK)
            if tt: [teeth(u, 1, h, .085) for u, h in ((-.74, .13), (-.54, .20), (-.33, .15), (-.12, .22), (.10, .15), (.31, .21), (.53, .14), (.74, .15))]
            if tb_: [teeth(u, -1, h, .085) for u, h in ((-.62, .15), (-.42, .19), (-.02, .14), (.22, .20), (.44, .14), (.64, .17))]
        ring = [pt(u, top(u), .03 if dr > .03 else .005) + (.062 if dr > .03 else .026,) for u in us] + [pt(u, bot(u), .04 if dr > .03 else .005) + (.085 if dr > .03 else .026,) for u in us[::-1]][1:-1]; put(sweep(w + "_lip_" + n, ring, lip if dr > .03 else mt("line", "#123c3c" if not mom else L["lip"], rough=.4), k=12, closed=True), r.neck, NK)
        if not mom and n not in ("sad", "sadt", "smirk", "small"):  # drool hangs from the lower lip
            for u, l in ((-.58, .30), (-.40, .52), (-.26, .22), (.36, .24), (.56, .42)): x, y, z = pt(u, bot(u), .10); put(sweep(w + "_dr", [(x, y, z + .02, .035), (x, y - .02, z - l * .5, .020), (x, y - .01, z - l, .030)], dro, 5, 10), r.neck, NK); put(sph((x, y - .01, z - l - .01), (.042, .042, .055), dro, 14), r.neck, NK)
        groups[n] = new[a0:]
    # ---- tentacles: an arm on each shoulder joint, three legs on each hip joint; suckers on the inside
    def tent(P, e, at, flip=1, cups=(.25, .95), side=(0, -1, 0)):
        put(sweep(w + "_tent", P, sk, 12, 20), e, at); c = spline(P, 12); n = len(c)
        for i in range(int(n * cups[0]), int(n * cups[1]), 4): p = V(c[i][:3]); d = (V(c[min(n - 1, i + 1)][:3]) - V(c[i - 1][:3])).normalized(); s = V(side); s = (s - d * s.dot(d)).normalized(); R_ = c[i][3]; o = sph(p + s * R_ * .90, (R_ * .42,) * 3, cup, 12); put(o, e, at)
    for q, arm in ((1, r.aL), (-1, r.aR)):
        tent([(q * .78, .04, 3.60, .36), (q * 1.22, .02, 3.50, .31), (q * 1.58, -.02, 3.02, .25), (q * 1.62, -.04, 2.50, .20), (q * 1.44, -.10, 2.14, .165), (q * 1.30, -.30, 2.04, .135), (q * 1.42, -.48, 2.12, .105), (q * 1.64, -.42, 2.26, .075), (q * 1.68, -.22, 2.30, .03)], arm, (q * 1.5, 0, 3.8))
    for q, leg in ((1, r.lL), (-1, r.lR)) if not mom else ():  # (his mom is only ever seen on the big screen, from the belly up)
        for a, l in ((22, 1.0), (72, 1.12), (128, 1.0)):
            dx, dy = SN(rad(a)) * q, -C(rad(a)); f = lambda d, z, R_, s=0: (q * .22 + dx * d * l - dy * s * q, .04 + dy * d * l + dx * s * q, z, R_); tent([f(.20, 1.98, .46), f(.58, 1.30, .40), f(.92, .58, .32), f(1.34, .22, .22), f(1.86, .17, .16, .10), f(2.22, .36, .11, .24), f(2.20, .66, .075, .34), f(1.98, .70, .03, .36)], leg, (q * .5, 0, 2), cups=(.40, .9), side=(dx, dy, .15))
    # ---- what they wear
    gold = mt("gold", "#d8a23a", rough=.25, metal=.6, glow=.10)
    if not mom:  # the crown that is too small for him, and a short royal cape
        n = 60; R0 = .34; vs = []; h = lambda a: .22 + .20 * (1 - abs(((a / (2 * PI) * 6) % 1) * 2 - 1))
        for i in range(n): a = 2 * PI * i / n; vs += [(R0 * SN(a), -R0 * C(a), 0), (R0 * 1.14 * SN(a), -R0 * 1.14 * C(a), h(a))]
        cr = cast.obj("crown", vs, [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)], [gold], smooth=False); s = cr.modifiers.new("s", "SOLIDIFY"); s.thickness = .05; cr.rotation_euler = (rad(-5), rad(10), 0); cr.location = (.10, .02, 6.06); put(cr, r.neck, NK)
        for i in range(6): a = 2 * PI * i / 6; put(sph((.12 + R0 * 1.09 * SN(a), .01 - R0 * 1.09 * C(a), 6.16 - .06 * SN(a)), (.055,) * 3, mt("gem", "#d82a4e", rough=.15, glow=.3), 12), r.neck, NK)
    else:  # curlers and pearls
        cur = mt("curl", "#e88a4a", rough=.5)
        for x, z in ((-.50, 5.94), (0, 6.16), (.50, 5.94)):
            put(cast.limbbox((x, -.02, z), (.34, .30, .24), cur, .09), r.neck, NK); put(cast.limbbox((x, .36, z - .04), (.34, .30, .24), cur, .09), r.neck, NK)
        for i in range(17): a = rad(-96 + 12 * i); put(sph((.74 * SN(a), .02 - .70 * C(a), 3.80 - .12 * C(a)), (.095,) * 3, mt("pearl", "#f6efe2", rough=.15), 14), r.body, B)
    r.objs = [o for o in new if o.type != "EMPTY"]; allm = [o for g in groups.values() for o in g]
    def face(k):
        ey, mo = FACE.get(k) or FACE[k.split("+")[0]]; u, tl, l, p, lx, lz = EYES[ey]; brow = {"evil": 1, "angry": 1, "shout": 1}.get(ey, 0)
        if "blink" in k: u, l = .62, .40
        up.rotation_euler = (rad(-(84 - 150 * u)), rad(tl), 0); lo.rotation_euler = (rad(78 - 150 * l), 0, 0); iris.rotation_euler = (rad(lz - (6 if brow else 0)), 0, rad(lx)); blk.scale = (p * 1.0 / SN(1), 1, p * 1.0 / SN(1)); col.scale = (p * 1.65 / SN(1), 1, p * 1.65 / SN(1)); iris_fix(blk, p, 1.012); iris_fix(col, p * 1.65, 1.006)
        for o in allm: o.hide_render = True
        for o in groups[mo]: o.hide_render = False
    def iris_fix(o, p, lift):  # keep the patch on the ball at any size
        o.scale = (1, 1, 1); a = min(1.2, p * 2.0); N, K = 40, 6; co = [0, -ER * lift, 0]
        for j in range(1, K + 1):
            for i in range(N): co += [ER * lift * SN(a * j / K) * C(2 * PI * i / N), -ER * lift * C(a * j / K), ER * lift * SN(a * j / K) * SN(2 * PI * i / N)]
        o.data.vertices.foreach_set("co", co); o.data.update()
    pose0 = r.pose
    def pose(p, sway=0.0):  # a tentacle does not stick out like a stiff leg when he sits: it hangs over the edge of the seat
        p = dict(p)
        for k in ("lL", "lR"):
            if k in p and abs(p[k][0]) > 30: p[k] = (math.copysign(30 + (abs(p[k][0]) - 30) * .12, p[k][0]),) + tuple(p[k][1:])
        pose0(p, sway)
    r.pose = pose
    r.face = face; face("neutral")
_d = VW.dress
def dress(r): return build(r) if r.who in LOOKS else _d(r)
VW.dress = dress
